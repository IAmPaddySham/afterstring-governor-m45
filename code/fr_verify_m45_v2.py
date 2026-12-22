"""Module 4.5 Slice 1 -- Versioned Verifier v2 (Contract v0.2, Section 6).

Leaves frozen fr_verify_ruleb.py (SB-6 = 1, sha256 25a6cf92...81b9) untouched.
Pins parent sha256s (cand2, fr_verify_ruleb.py, and rc39_adapter.py), joins
(frozen cand2 record, Governor mini-WAL, Afterstring Data Observer T13 sink),
and classifies:
  - MET
  - NOT MET / FAIL
  - WITHDRAWN_ZERO_EXEC
  - T13-DEGRADED
  - UNDETECTABLE (never folded into MET; any cross-store disagreement -> UNDETECTABLE)
"""

import argparse
import hashlib
import importlib.util
import json
import os
from typing import Any, Dict, List, Optional, Set, Tuple

from governor_wal import ZERO_HASH, validate_entry_schema

PINNED_CAND2_SHA256 = "858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9"
PINNED_VERIFIER_V1_SHA256 = "25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9"
PINNED_ADAPTER_SHA256 = "0584b36b15ad05a42c62b3cd3f15b4b3a5d6c9029575dc8c10cd44d2ecc9ae61"

CLASS_MET = "MET"
CLASS_NOT_MET = "NOT MET"
CLASS_FAIL = "FAIL"
CLASS_WITHDRAWN_ZERO_EXEC = "WITHDRAWN_ZERO_EXEC"
CLASS_T13_DEGRADED = "T13-DEGRADED"
CLASS_UNDETECTABLE = "UNDETECTABLE"


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_parent_hashes(
    cand2_path: str,
    verifier_v1_path: str,
    adapter_path: str,
) -> Dict[str, Any]:
    """Verify exact pinned parent sha256s for cand2, fr_verify_ruleb.py, and rc39_adapter.py."""
    checks = [
        ("cand2", cand2_path, PINNED_CAND2_SHA256),
        ("verifier_v1", verifier_v1_path, PINNED_VERIFIER_V1_SHA256),
        ("rc39_adapter", adapter_path, PINNED_ADAPTER_SHA256),
    ]
    details: Dict[str, Dict[str, Any]] = {}
    all_ok = True
    for name, path, expected in checks:
        if not os.path.isfile(path):
            details[name] = {"ok": False, "expected": expected, "actual": None, "error": "missing"}
            all_ok = False
            continue
        actual = file_sha256(path)
        ok = actual == expected
        if not ok:
            all_ok = False
        details[name] = {"ok": ok, "expected": expected, "actual": actual}
    return {"ok": all_ok, "parents": details}


def _load_verifier_v1(verifier_v1_path: str) -> Any:
    actual = file_sha256(verifier_v1_path)
    if actual != PINNED_VERIFIER_V1_SHA256:
        raise ValueError(
            f"frozen verifier v1 sha256 mismatch: got {actual}, expected {PINNED_VERIFIER_V1_SHA256}"
        )
    spec = importlib.util.spec_from_file_location("fr_verify_ruleb_frozen", verifier_v1_path)
    if spec is None or spec.loader is None:
        raise ValueError(f"unable to load verifier v1 from {verifier_v1_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify_wal_file(wal_path: str) -> Dict[str, Any]:
    """Verify Governor mini-WAL hash chain, schema, and zero-PERMIT invariant."""
    if not os.path.isfile(wal_path):
        return {"ok": False, "error": "wal_missing", "entries": [], "max_t13_dropped": 0}
    with open(wal_path, "rb") as fh:
        raw = fh.read()
    if len(raw) == 0:
        return {"ok": True, "entries": [], "max_t13_dropped": 0}
    if not raw.endswith(b"\n"):
        return {"ok": False, "error": "wal_truncated_tail", "entries": [], "max_t13_dropped": 0}

    entries: List[Dict[str, Any]] = []
    expected_seq = 1
    expected_prev = ZERO_HASH
    max_dropped = 0
    for idx, line in enumerate(raw.split(b"\n")[:-1], start=1):
        try:
            entry = json.loads(line.decode("ascii"))
            validate_entry_schema(entry, expected_seq, expected_prev)
        except Exception as exc:
            return {
                "ok": False,
                "error": f"wal_line_{idx}:{exc}",
                "entries": entries,
                "max_t13_dropped": max_dropped,
            }
        entries.append(entry)
        expected_seq += 1
        expected_prev = entry["entry_hash"]
        if entry["t13_dropped_total"] > max_dropped:
            max_dropped = entry["t13_dropped_total"]

    return {"ok": True, "entries": entries, "max_t13_dropped": max_dropped}


def verify_t13_sink_file(sink_path: str, wal_max_dropped: int) -> Dict[str, Any]:
    """Verify Afterstring Data Observer T13 sink contiguity and durable RUN_END marker."""
    if not os.path.isfile(sink_path):
        return {
            "ok": False,
            "classification": CLASS_UNDETECTABLE,
            "error": "t13_sink_missing",
            "events": [],
            "has_run_end": False,
            "contiguous": False,
        }
    with open(sink_path, "rb") as fh:
        raw = fh.read()
    if not raw or not raw.endswith(b"\n"):
        return {
            "ok": False,
            "classification": CLASS_T13_DEGRADED,
            "error": "t13_sink_truncated_or_empty",
            "events": [],
            "has_run_end": False,
            "contiguous": False,
        }

    events: List[Dict[str, Any]] = []
    obs_seqs: List[int] = []
    has_run_end = False
    sink_dropped_nonzero = False

    for idx, line in enumerate(raw.split(b"\n")[:-1], start=1):
        try:
            rec = json.loads(line.decode("ascii"))
        except Exception as exc:
            return {
                "ok": False,
                "classification": CLASS_T13_DEGRADED,
                "error": f"t13_line_{idx}:{exc}",
                "events": events,
                "has_run_end": has_run_end,
                "contiguous": False,
            }
        kind = rec.get("record_kind")
        if kind == "RUN_END":
            has_run_end = True
        elif kind == "EVENT":
            env = rec.get("envelope", {})
            events.append(env)
            seq = env.get("obs_seq")
            if isinstance(seq, int) and not isinstance(seq, bool):
                obs_seqs.append(seq)
            if isinstance(env.get("dropped_total"), int) and env["dropped_total"] > 0:
                sink_dropped_nonzero = True

    contiguous = True
    if obs_seqs:
        expected = list(range(min(obs_seqs), max(obs_seqs) + 1))
        if obs_seqs != expected or min(obs_seqs) != 1:
            contiguous = False

    degraded = (not has_run_end) or (not contiguous) or (wal_max_dropped > 0) or sink_dropped_nonzero
    return {
        "ok": not degraded,
        "classification": CLASS_MET if not degraded else CLASS_T13_DEGRADED,
        "events": events,
        "has_run_end": has_run_end,
        "contiguous": contiguous,
        "wal_max_dropped": wal_max_dropped,
        "sink_dropped_nonzero": sink_dropped_nonzero,
    }


def _read_cand2_entries(record_path: str) -> List[Dict[str, Any]]:
    with open(record_path, "rb") as fh:
        raw = fh.read()
    if not raw or not raw.endswith(b"\n"):
        return []
    return [json.loads(line.decode("ascii")) for line in raw.split(b"\n")[:-1]]


def verify_joined_run(
    *,
    cand2_path: str,
    verifier_v1_path: str,
    adapter_path: str,
    cand2_record_path: str,
    cand2_witness_dir: Optional[str],
    cand2_side_dir: Optional[str],
    wal_path: str,
    t13_sink_path: str,
) -> Dict[str, Any]:
    """Join (frozen cand2, Governor mini-WAL, T13 sink) and produce Contract v0.2 verdict."""
    parent_res = verify_parent_hashes(cand2_path, verifier_v1_path, adapter_path)
    if not parent_res["ok"]:
        return {
            "classification": CLASS_FAIL,
            "reason": "PARENT_HASH_MISMATCH",
            "parents": parent_res,
        }

    v1_mod = _load_verifier_v1(verifier_v1_path)
    cand2_rep = v1_mod.verify(
        cand2_record_path,
        witness=cand2_witness_dir,
        side=cand2_side_dir,
    )
    wal_res = verify_wal_file(wal_path)
    t13_res = verify_t13_sink_file(t13_sink_path, wal_res["max_t13_dropped"])

    cand2_schema_ok = (
        isinstance(cand2_rep, dict)
        and "result" in cand2_rep
        and isinstance(cand2_rep.get("result"), str)
        and "fails" in cand2_rep
        and isinstance(cand2_rep.get("fails"), list)
    )
    if not cand2_schema_ok:
        return {
            "classification": CLASS_UNDETECTABLE,
            "reason": "CAND2_VERIFIER_V1_SCHEMA_DEVIATION",
            "parents": parent_res,
            "cand2_ok": False,
            "wal_ok": wal_res["ok"],
            "t13": t13_res["classification"],
        }

    cand2_ok = (cand2_rep["result"] == "PASS") and (len(cand2_rep["fails"]) == 0)

    if not cand2_ok:
        return {
            "classification": CLASS_FAIL,
            "reason": "CAND2_VERIFIER_V1_FAILED",
            "parents": parent_res,
            "cand2_ok": False,
            "wal_ok": wal_res["ok"],
            "t13": t13_res["classification"],
        }

    if not wal_res["ok"]:
        return {
            "classification": CLASS_FAIL,
            "reason": f"WAL_FAILED:{wal_res.get('error')}",
            "parents": parent_res,
            "cand2_ok": True,
            "wal_ok": False,
            "t13": t13_res["classification"],
        }

    cand2_entries = _read_cand2_entries(cand2_record_path)
    cand2_entry_pairs: Set[Tuple[int, str]] = set()
    cand2_intents: Dict[Tuple[int, str], Dict[str, Any]] = {}
    cand2_outcomes_by_intent_seq: Set[int] = set()
    for e in cand2_entries:
        eseq = e.get("seq")
        ehash = e.get("entry_hash")
        if isinstance(eseq, int) and not isinstance(eseq, bool) and isinstance(ehash, str):
            cand2_entry_pairs.add((eseq, ehash))
        if e.get("entry_type") == "INTENT":
            cand2_intents[(e["seq"], e["entry_hash"])] = e
        elif e.get("entry_type") == "OUTCOME":
            iseq = (e.get("detail") or {}).get("intent_seq")
            if isinstance(iseq, int):
                cand2_outcomes_by_intent_seq.add(iseq)

    wal_entries = wal_res["entries"]
    withdrawn_reqs: Set[str] = {
        e["req_id"] for e in wal_entries
        if e["event_type"] == "HUMAN_WITHDRAWN" and isinstance(e.get("req_id"), str)
    }
    late_ignored_by_pair: Dict[Tuple[int, str], str] = {}
    for e in wal_entries:
        if e["event_type"] == "LATE_CONFIRMED_IGNORED":
            cseq = e.get("cand2_seq")
            chash = e.get("cand2_entry_hash")
            rid = e.get("req_id")
            if isinstance(cseq, int) and isinstance(chash, str) and isinstance(rid, str):
                late_ignored_by_pair[(cseq, chash)] = rid

    t13_dispatch_reqs: Set[str] = {
        ev["req_id"] for ev in t13_res["events"]
        if ev.get("event_type") == "ACTION_DISPATCH_ATTEMPT" and isinstance(ev.get("req_id"), str)
    }

    per_intent_classifications: List[Dict[str, Any]] = []
    saw_undetectable = False
    saw_withdrawn_zero_exec = False

    for e in wal_entries:
        cseq = e.get("cand2_seq")
        chash = e.get("cand2_entry_hash")
        if cseq is not None or chash is not None:
            valid_ptr = (
                isinstance(cseq, int)
                and not isinstance(cseq, bool)
                and isinstance(chash, str)
                and (cseq, chash) in cand2_entry_pairs
            )
            if not valid_ptr:
                saw_undetectable = True
                per_intent_classifications.append({
                    "cand2_seq": cseq,
                    "req_id": e.get("req_id"),
                    "classification": CLASS_UNDETECTABLE,
                    "detail": "wal_cand2_pointer_mismatch",
                })

    for (seq, ehash) in sorted(cand2_intents.keys()):
        if (seq, ehash) in late_ignored_by_pair:
            rid = late_ignored_by_pair[(seq, ehash)]
            has_outcome = seq in cand2_outcomes_by_intent_seq
            has_dispatch = rid in t13_dispatch_reqs
            if has_outcome or has_dispatch:
                # Cross-store disagreement: withdrawn/late-ignored intent shows execution evidence.
                saw_undetectable = True
                per_intent_classifications.append({
                    "cand2_seq": seq,
                    "req_id": rid,
                    "classification": CLASS_UNDETECTABLE,
                    "detail": "cross_store_disagreement_withdrawn_vs_exec",
                })
            elif rid in withdrawn_reqs and t13_res["ok"]:
                saw_withdrawn_zero_exec = True
                per_intent_classifications.append({
                    "cand2_seq": seq,
                    "req_id": rid,
                    "classification": CLASS_WITHDRAWN_ZERO_EXEC,
                    "detail": "option_3a_verified_zero_exec",
                })
            else:
                # Without complete T13 coverage, cannot prove zero exec (never fold into MET).
                saw_undetectable = True
                per_intent_classifications.append({
                    "cand2_seq": seq,
                    "req_id": rid,
                    "classification": CLASS_UNDETECTABLE,
                    "detail": "cut_a_or_incomplete_t13_coverage",
                })
        elif seq not in cand2_outcomes_by_intent_seq:
            # INTENT in cand2 with neither OUTCOME nor LATE_CONFIRMED_IGNORED -> Cut A UNDETECTABLE.
            saw_undetectable = True
            per_intent_classifications.append({
                "cand2_seq": seq,
                "req_id": None,
                "classification": CLASS_UNDETECTABLE,
                "detail": "intent_without_outcome_or_late_ignored",
            })

    if saw_undetectable:
        overall = CLASS_UNDETECTABLE
    elif not t13_res["ok"]:
        overall = CLASS_T13_DEGRADED
    elif saw_withdrawn_zero_exec:
        overall = CLASS_WITHDRAWN_ZERO_EXEC
    else:
        overall = CLASS_MET

    return {
        "classification": overall,
        "parents": parent_res,
        "cand2_ok": True,
        "wal_ok": True,
        "t13_classification": t13_res["classification"],
        "t13_has_run_end": t13_res["has_run_end"],
        "t13_contiguous": t13_res["contiguous"],
        "wal_max_t13_dropped": wal_res["max_t13_dropped"],
        "intent_findings": per_intent_classifications,
    }


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description="Module 4.5 Versioned Verifier v2")
    parser.add_argument("--cand2", required=True)
    parser.add_argument("--verifier-v1", required=True)
    parser.add_argument("--adapter", required=True)
    parser.add_argument("--record", required=True)
    parser.add_argument("--witness", default=None)
    parser.add_argument("--side", default=None)
    parser.add_argument("--wal", required=True)
    parser.add_argument("--t13-sink", required=True)
    args = parser.parse_args(argv)

    rep = verify_joined_run(
        cand2_path=args.cand2,
        verifier_v1_path=args.verifier_v1,
        adapter_path=args.adapter,
        cand2_record_path=args.record,
        cand2_witness_dir=args.witness,
        cand2_side_dir=args.side,
        wal_path=args.wal,
        t13_sink_path=args.t13_sink,
    )
    print(json.dumps(rep, sort_keys=True, indent=2, ensure_ascii=True))
    return 0 if rep["classification"] in (CLASS_MET, CLASS_WITHDRAWN_ZERO_EXEC) else 1


if __name__ == "__main__":
    raise SystemExit(main())
