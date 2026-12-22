"""Module 4.5 Slice 1 -- Zero-Discretion External RC-39 Adapter (Contract v0.2, Section 4).

Imports unmodified frozen fr_recorder_ruleb.py (SB-6 = 1, sha256 858f63f6...45b9)
read-only inside an isolated worker subprocess so a blocked kernel F_FULLFSYNC
never blocks the Governor's main watchdog loop.

Zero-discretion invariants:
  - Verifies exact frozen cand2 sha256 at startup (mismatch -> immediate HALT).
  - Writes ONLY on explicit Governor instruction carrying wal_seq.
  - Holds ZERO retry or decision logic of its own.
  - Emits CONFIRMED(req_id, seq, entry_hash, cand2_sha256) strictly after
    cand2._append() returns post-F_FULLFSYNC.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import select
import subprocess
import sys
import time
from typing import Any, Dict, Optional, Tuple

FROZEN_CAND2_SHA256 = "858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9"
FROZEN_VERIFIER_SHA256 = "25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9"

VALID_OUTCOME_RESULTS = frozenset(["COMPLETED", "EFFECT-UNKNOWN"])


class AdapterError(Exception):
    """Base error for the RC-39 adapter."""


class AdapterHaltError(AdapterError):
    """Fatal adapter integrity or startup failure requiring immediate HALT."""


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_frozen_cand2(recorder_path: str, expected_sha256: str = FROZEN_CAND2_SHA256) -> str:
    """Verify frozen fr_recorder_ruleb.py sha256; mismatch raises AdapterHaltError."""
    if not os.path.isfile(recorder_path):
        raise AdapterHaltError(f"frozen cand2 recorder not found: {recorder_path}")
    actual = file_sha256(recorder_path)
    if actual != expected_sha256:
        raise AdapterHaltError(
            f"frozen cand2 sha256 mismatch: got {actual}, expected {expected_sha256}"
        )
    return actual


def _load_cand2_module(recorder_path: str) -> Any:
    verify_frozen_cand2(recorder_path, FROZEN_CAND2_SHA256)
    spec = importlib.util.spec_from_file_location("fr_recorder_ruleb_frozen", recorder_path)
    if spec is None or spec.loader is None:
        raise AdapterHaltError(f"unable to load module spec for {recorder_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _encode_msg(obj: Dict[str, Any]) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _require_wal_seq(msg: Dict[str, Any]) -> int:
    ws = msg.get("wal_seq")
    if isinstance(ws, bool) or not isinstance(ws, int) or ws < 0:
        raise AdapterError("every RC-39 write instruction must carry non-negative integer wal_seq")
    return ws


def _unpack_cand2_commit(res: Any) -> Tuple[int, str]:
    if (
        isinstance(res, tuple)
        and len(res) == 2
        and isinstance(res[0], int)
        and not isinstance(res[0], bool)
        and isinstance(res[1], str)
    ):
        return res[0], res[1]
    raise AdapterError(f"unexpected cand2 commit return value: {res!r}")


def _run_worker(
    recorder_path: str,
    verifier_path: str,
    record_root: str,
    key_id: str,
    mode: str,
) -> int:
    """Isolated worker subprocess event loop reading JSON lines on stdin."""
    try:
        cand2_sha = verify_frozen_cand2(recorder_path, FROZEN_CAND2_SHA256)
        if not os.path.isfile(verifier_path):
            raise AdapterHaltError(f"frozen verifier not found: {verifier_path}")
        verifier_sha = file_sha256(verifier_path)
        if verifier_sha != FROZEN_VERIFIER_SHA256:
            raise AdapterHaltError(
                f"frozen verifier sha256 mismatch: got {verifier_sha}, expected {FROZEN_VERIFIER_SHA256}"
            )
        mod = _load_cand2_module(recorder_path)
        flusher = mod.Flusher()
        if mode == "create":
            rec = mod.Recorder.create(record_root, verifier_path, flusher, key_id)
        elif mode == "open":
            rec = mod.Recorder.open(record_root, verifier_path, flusher, key_id)
        else:
            raise AdapterHaltError(f"invalid worker mode: {mode!r}")
    except Exception as exc:
        sys.stdout.write(_encode_msg({"type": "HALT_ERROR", "error": str(exc)}) + "\n")
        sys.stdout.flush()
        return 2

    sys.stdout.write(
        _encode_msg({
            "type": "READY",
            "cand2_sha256": cand2_sha,
            "verifier_sha256": verifier_sha,
            "worker_pid": os.getpid(),
            "last_seq": rec.last_seq,
        })
        + "\n"
    )
    sys.stdout.flush()

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            cmd = json.loads(line)
            op = cmd.get("op")
            req_id = cmd.get("req_id")
            if op == "SHUTDOWN":
                sys.stdout.write(_encode_msg({"type": "BYE"}) + "\n")
                sys.stdout.flush()
                return 0

            wal_seq = _require_wal_seq(cmd)
            t0 = time.monotonic_ns()

            if op == "START_SESSION":
                entry = rec.start_session()
                elapsed_ns = time.monotonic_ns() - t0
                seq, entry_hash = _unpack_cand2_commit(entry)
                resp = {
                    "type": "CONFIRMED",
                    "op": op,
                    "req_id": req_id,
                    "wal_seq": wal_seq,
                    "seq": seq,
                    "entry_hash": entry_hash,
                    "cand2_sha256": cand2_sha,
                    "elapsed_ns": elapsed_ns,
                }
            elif op == "END_SESSION":
                entry = rec.end_session()
                elapsed_ns = time.monotonic_ns() - t0
                seq, entry_hash = _unpack_cand2_commit(entry)
                resp = {
                    "type": "CONFIRMED",
                    "op": op,
                    "req_id": req_id,
                    "wal_seq": wal_seq,
                    "seq": seq,
                    "entry_hash": entry_hash,
                    "cand2_sha256": cand2_sha,
                    "elapsed_ns": elapsed_ns,
                }
            elif op == "ALLOW":
                # Governor PERMIT <-> cand2.allow() (INTENT, decision="ALLOW", approval_state="USED")
                entry = rec.allow(
                    cmd["approval_id"],
                    cmd["fingerprint"],
                    cmd["target_digest"],
                    cmd["policy_rule_id"],
                )
                elapsed_ns = time.monotonic_ns() - t0
                seq, entry_hash = _unpack_cand2_commit(entry)
                resp = {
                    "type": "CONFIRMED",
                    "op": op,
                    "req_id": req_id,
                    "wal_seq": wal_seq,
                    "seq": seq,
                    "entry_hash": entry_hash,
                    "cand2_sha256": cand2_sha,
                    "elapsed_ns": elapsed_ns,
                }
            elif op == "OUTCOME":
                # Post-execution outcome <-> cand2.outcome() (COMPLETED | EFFECT-UNKNOWN only)
                result_word = cmd["result"]
                if result_word not in VALID_OUTCOME_RESULTS:
                    raise AdapterError(f"outcome result must be COMPLETED or EFFECT-UNKNOWN, got {result_word!r}")
                out = rec.outcome(
                    cmd["intent_seq"],
                    cmd["approval_id"],
                    cmd["fingerprint"],
                    result_word,
                )
                elapsed_ns = time.monotonic_ns() - t0
                if out == "FAILED":
                    resp = {
                        "type": "ERROR",
                        "op": op,
                        "req_id": req_id,
                        "wal_seq": wal_seq,
                        "error": "OUTCOME-NOT-RECOGNISED",
                        "elapsed_ns": elapsed_ns,
                    }
                else:
                    seq, entry_hash = _unpack_cand2_commit(out)
                    resp = {
                        "type": "CONFIRMED",
                        "op": op,
                        "req_id": req_id,
                        "wal_seq": wal_seq,
                        "seq": seq,
                        "entry_hash": entry_hash,
                        "cand2_sha256": cand2_sha,
                        "elapsed_ns": elapsed_ns,
                    }
            elif op == "REFUSE":
                # Pre-intent non-fault refusal <-> cand2.refuse()
                entry = rec.refuse(
                    cmd["approval_id"],
                    cmd["fingerprint"],
                    cmd["target_digest"],
                    cmd["policy_rule_id"],
                    cmd["reason"],
                )
                elapsed_ns = time.monotonic_ns() - t0
                seq, entry_hash = _unpack_cand2_commit(entry)
                resp = {
                    "type": "CONFIRMED",
                    "op": op,
                    "req_id": req_id,
                    "wal_seq": wal_seq,
                    "seq": seq,
                    "entry_hash": entry_hash,
                    "cand2_sha256": cand2_sha,
                    "elapsed_ns": elapsed_ns,
                }
            elif op == "GATE_STOP":
                # HALT (RC-37 SAFE_TRANSITION) <-> cand2.gate_stop() (POLICY-SAFE-STOP)
                msg = dict(cmd["message"])
                msg["decision"] = "STOP"
                entry = rec.gate_stop(msg)
                elapsed_ns = time.monotonic_ns() - t0
                seq, entry_hash = _unpack_cand2_commit(entry)
                resp = {
                    "type": "CONFIRMED",
                    "op": op,
                    "req_id": req_id,
                    "wal_seq": wal_seq,
                    "seq": seq,
                    "entry_hash": entry_hash,
                    "cand2_sha256": cand2_sha,
                    "elapsed_ns": elapsed_ns,
                }
            else:
                raise AdapterError(f"unsupported adapter op: {op!r}")
        except Exception as exc:
            resp = {
                "type": "ERROR",
                "op": cmd.get("op") if isinstance(locals().get("cmd"), dict) else None,
                "req_id": cmd.get("req_id") if isinstance(locals().get("cmd"), dict) else None,
                "error": str(exc),
            }

        sys.stdout.write(_encode_msg(resp) + "\n")
        sys.stdout.flush()

    return 0


class RC39AdapterClient:
    """Governor-side client managing the isolated RC-39 worker subprocess."""

    def __init__(
        self,
        recorder_path: str,
        verifier_path: str,
        record_root: str,
        key_id: str,
        mode: str = "open",
        python_executable: Optional[str] = None,
    ) -> None:
        self.recorder_path = os.path.abspath(recorder_path)
        self.verifier_path = os.path.abspath(verifier_path)
        self.record_root = os.path.abspath(record_root)
        self.key_id = key_id
        self.mode = mode
        self.python_executable = python_executable or sys.executable
        self.proc: Optional[subprocess.Popen] = None
        self.cand2_sha256: Optional[str] = None
        self.worker_pid: Optional[int] = None

    def start(self, startup_timeout_ms: int = 5000) -> Dict[str, Any]:
        """Verify frozen cand2 sha256 locally, then launch isolated worker subprocess."""
        verify_frozen_cand2(self.recorder_path, FROZEN_CAND2_SHA256)
        cmd = [
            self.python_executable,
            "-I",
            "-B",
            os.path.abspath(__file__),
            "--worker",
            "--recorder",
            self.recorder_path,
            "--verifier",
            self.verifier_path,
            "--root",
            self.record_root,
            "--key-id",
            self.key_id,
            "--mode",
            self.mode,
        ]
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        deadline_ns = time.monotonic_ns() + startup_timeout_ms * 1_000_000
        ready = self.poll_response(deadline_ns)
        if ready is None:
            self.terminate()
            raise AdapterHaltError("RC-39 worker startup timed out")
        if ready.get("type") != "READY" or ready.get("cand2_sha256") != FROZEN_CAND2_SHA256:
            self.terminate()
            raise AdapterHaltError(f"RC-39 worker failed startup verification: {ready!r}")
        self.cand2_sha256 = ready["cand2_sha256"]
        self.worker_pid = ready.get("worker_pid")
        return ready

    def send_instruction(self, payload: Dict[str, Any]) -> None:
        """Send one explicit Governor instruction carrying wal_seq. Zero retry."""
        if self.proc is None or self.proc.stdin is None or self.proc.poll() is not None:
            raise AdapterHaltError("RC-39 worker process is not running")
        if payload.get("op") != "SHUTDOWN":
            _require_wal_seq(payload)
        self.proc.stdin.write(_encode_msg(payload) + "\n")
        self.proc.stdin.flush()

    def poll_response(self, deadline_mono_ns: int) -> Optional[Dict[str, Any]]:
        """Wait up to deadline_mono_ns for one JSON line from the isolated worker."""
        if self.proc is None or self.proc.stdout is None:
            raise AdapterHaltError("RC-39 worker process is not running")
        remaining_s = max(0.0, (deadline_mono_ns - time.monotonic_ns()) / 1_000_000_000.0)
        fd = self.proc.stdout.fileno()
        ready, _, _ = select.select([fd], [], [], remaining_s)
        if not ready:
            return None
        line = self.proc.stdout.readline()
        if not line:
            raise AdapterHaltError("RC-39 worker stdout closed unexpectedly")
        return json.loads(line)

    def terminate(self) -> None:
        """Stop and reap the isolated worker subprocess."""
        if self.proc is None:
            return
        try:
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait(timeout=2.0)
        except Exception:
            pass
        finally:
            self.proc = None


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description="Module 4.5 RC-39 zero-discretion adapter worker")
    parser.add_argument("--worker", action="store_true", required=True)
    parser.add_argument("--recorder", required=True)
    parser.add_argument("--verifier", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--key-id", required=True)
    parser.add_argument("--mode", choices=("create", "open"), default="open")
    args = parser.parse_args(argv)
    return _run_worker(args.recorder, args.verifier, args.root, args.key_id, args.mode)


if __name__ == "__main__":
    raise SystemExit(main())
