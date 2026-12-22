#!/usr/bin/env python3
"""Afterstring Module 4.6: the separate stop-code verifier, STOPCODE candidate (M8; SC-4).

STOPCODE slice (Paddy, 10 Dec 2026, 5:20 PM PST, SC-4: "a new separate verifier; fr_verify.py not
edited"). A new file: the S1-FORMAT verifier checks plus the reason code on each STOP, RELEASE and
COPY-MISSED entry, and S1-form records reported on their own line (SC-5). Reads only.

Candidate, for Paddy. It does not import the recorder and shares no module with it: it has
its own encoder (written by hand, not json.dumps), its own field list and its own checkpoint
parser, so a bug in the recorder is not copied here (H10). Standard library only; reads only.
Prints counts first, then each failure with where it is, then one RESULT line.
Exit 0 = PASS, 1 = FAIL, 2 = usage.
"""
import hashlib
import json
import os
import re
import sys

ZERO = "0" * 64
ORIGIN = "afterstring-4.6-slice1-synthetic"
EVERY = 100
S1_WRITER_BUILD = "c4f4c74cb89017166f023bad078ab7ebfbdf47e7d2c34462367b979743f564de"
# STOPCODE: the sha256 of the S1-FORMAT writer file as filed (spec L405 to L410). A record whose
# governing lot (GENESIS or the latest SESSION-START) names this build was written before the code
# fix: its S1-form entries are reported on their own line, never failed and never rewritten (SC-5).
STOP_CODE = {"paddy": "HUMAN-STOP", "gate": "POLICY-SAFE-STOP"}  # spec L368, L384; 4.5 L1714, L1722
DECISIONS = (None, "ALLOW", "REFUSE", "STOP", "RELEASE")  # RC-30 (QA L5411); HOLD is not in S1
NO_CODE = frozenset(["GENESIS", "SESSION-START", "SESSION-END", "INTENT", "OUTCOME"])  # QA L5220, L5402
CAUSES = ("absent", "readback-mismatch", "copy-failed")
FIELD_SET = frozenset(["approval_id", "decider", "decision", "detail", "entry_hash",
                       "entry_type", "fingerprint", "mark", "mono_ms", "policy_rule_id",
                       "prev_hash", "reason_code", "schema", "seq", "target_digest",
                       "wall_time"])
TYPES = frozenset(["GENESIS", "SESSION-START", "SELF-TEST", "INTENT", "OUTCOME", "REFUSE",
                   "STOP", "RELEASE", "GAP", "COPY-MISSED", "HALT", "RESTART-CAUSE",
                   "SESSION-END"])
GAP_KEYS = frozenset(["after_seq", "byte_count", "gap_cause", "side_file", "side_file_sha256"])
FP_NAMES = frozenset(["who", "operation", "target_and_destination", "parameters",
                      "tool_version", "policy_version"])
CKPT_RE = re.compile(r"^ckpt-([0-9]{8})\.txt$")
BESIDE_RE = re.compile(r"^ckpt-([0-9]{8})\.r([1-9][0-9]*)\.txt$")  # RULE B (V1, D2): beside copies
SIDE_RE = re.compile(r"^torn-after-([0-9]{8})\.bin$")


class Bad(Exception):
    pass


# ---------- own encoder (BF-1 candidate, written independently of the recorder) ----------
_SHORT = {34: "\\\"", 92: "\\\\", 8: "\\b", 12: "\\f", 10: "\\n", 13: "\\r", 9: "\\t"}


def canon_str(s):
    out = ["\""]
    for ch in s:
        o = ord(ch)
        if o in _SHORT:
            out.append(_SHORT[o])
        elif 0x20 <= o <= 0x7E:
            out.append(ch)
        elif o > 0xFFFF:
            o -= 0x10000
            out.append("\\u%04x\\u%04x" % (0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)))
        else:
            out.append("\\u%04x" % o)
    out.append("\"")
    return "".join(out)


def canon(v):
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        raise Bad("floating-point number")
    if isinstance(v, str):
        return canon_str(v)
    if isinstance(v, list):
        return "[" + ",".join(canon(x) for x in v) + "]"
    if isinstance(v, dict):
        for k in v:
            if not isinstance(k, str):
                raise Bad("non-string key")
        return "{" + ",".join(canon_str(k) + ":" + canon(v[k]) for k in sorted(v)) + "}"
    raise Bad("type not allowed")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def strict_load(b):
    def no_float(x):
        raise Bad("floating-point number")

    def no_const(x):
        raise Bad("non-finite constant")

    def pairs(p):
        d = {}
        for k, v in p:
            if k in d:
                raise Bad("duplicate key")
            d[k] = v
        return d
    return json.loads(b.decode("ascii"), parse_float=no_float, parse_constant=no_const,
                      object_pairs_hook=pairs)


def hex64(x):
    return isinstance(x, str) and len(x) == 64 and all(c in "0123456789abcdef" for c in x)


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


# ---------- schema (BF-2 candidate, own copy) ----------
def schema_problems(e):
    p = []
    if set(e) != FIELD_SET:
        p.append("field set differs")
        return p
    if e["schema"] != 1:
        p.append("schema version")
    if not is_int(e["seq"]) or e["seq"] < 1:
        p.append("seq")
    t = e["entry_type"]
    if t not in TYPES:
        p.append("entry_type")
    if not hex64(e["prev_hash"]) or not hex64(e["entry_hash"]):
        p.append("hash text")
    if not isinstance(e["detail"], dict):
        p.append("detail")
        return p
    if e["mark"] not in (None, "INTENT", "OUTCOME"):
        p.append("mark")
    if not isinstance(e["wall_time"], str):
        p.append("wall_time")
    if e["mono_ms"] is not None and not is_int(e["mono_ms"]):
        p.append("mono_ms")
    if t == "INTENT" and (e["decision"] != "ALLOW" or e["mark"] != "INTENT"
                          or not isinstance(e["approval_id"], str)):
        p.append("INTENT fields")
    if t == "OUTCOME" and (e["mark"] != "OUTCOME" or e["reason_code"] is not None):
        p.append("OUTCOME fields")
    if t == "REFUSE" and (e["decision"] != "REFUSE" or not isinstance(e["reason_code"], str)
                          or not isinstance(e["approval_id"], str)):
        p.append("REFUSE fields")
    if t == "GAP" and (e["reason_code"] != "GAP" or set(e["detail"]) != GAP_KEYS):
        p.append("GAP fields")
    if t == "SELF-TEST":
        if set(e["detail"]) != {"result", "session"}:
            p.append("SELF-TEST detail")
        elif e["detail"]["result"] == "FAIL" and e["reason_code"] != "SELF-TEST-FAILED":
            p.append("SELF-TEST-FAILED code")
        elif e["detail"]["result"] == "PASS" and e["reason_code"] is not None:
            p.append("SELF-TEST pass code")
    return p


# ---------- STOPCODE: the reason code on STOP, RELEASE and COPY-MISSED (SC-4, SC-5) ----------
def code_check(e, s1_lot):
    """Returns (fail kind or None, S1-form note or None) for one entry."""
    t, rc, dec, who = e["entry_type"], e["reason_code"], e["decision"], e["decider"]
    if dec not in DECISIONS:
        return "DECISION-VALUE", None
    if t == "STOP":
        want = STOP_CODE.get(who)
        if dec != "STOP" or want is None:
            return "STOP-FIELDS", None
        if rc == want:
            return None, None
        if rc is None and s1_lot and who == "paddy":
            return None, "STOP with a null code"
        return ("STOP-CODE-MISSING" if rc is None else "STOP-CODE-WRONG"), None
    if t == "RELEASE":
        if dec != "RELEASE" or who != "paddy":
            return "RELEASE-FIELDS", None
        if rc == "RELEASE":
            return None, None
        if rc is None and s1_lot:
            return None, "RELEASE with a null code"
        return ("RELEASE-CODE-MISSING" if rc is None else "RELEASE-CODE-WRONG"), None
    if t == "COPY-MISSED":
        d = e["detail"]
        if (dec is not None or who is not None or set(d) != {"cause", "due_seq"}
                or d["cause"] not in CAUSES or not is_int(d["due_seq"])):
            return "COPY-MISSED-FIELDS", None
        if rc is None:
            return None, None
        if rc == "COPY-MISSED" and s1_lot:
            return None, "COPY-MISSED carrying the code COPY-MISSED"
        return "COPY-MISSED-CARRIES-CODE", None
    if t in NO_CODE and rc is not None:
        return "CODE-WHERE-NONE-NAMED", None
    return None, None


def parse_ckpt_text(b):
    """Own parser for the BF-3 candidate text. Returns (size, head) or raises Bad."""
    try:
        s = b.decode("ascii")
    except UnicodeDecodeError:
        raise Bad("not ASCII")
    if not s.endswith("\n"):
        raise Bad("no final LF")
    lines = s[:-1].split("\n")
    if lines[0] != "afterstring-4.6-checkpoint 1":
        raise Bad("first line")
    kv = {}
    for ln in lines[1:]:
        k, sep, v = ln.partition(": ")
        if not sep or k in kv:
            raise Bad("line form")
        kv[k] = v
    allowed = [{"origin", "size", "head", "signature"},
               {"origin", "size", "head", "signature", "date"}]
    if set(kv) not in allowed:
        raise Bad("line set")
    if kv["origin"] != ORIGIN:
        raise Bad("origin")
    if not re.fullmatch(r"[1-9][0-9]*", kv["size"]) or not hex64(kv["head"]):
        raise Bad("size or head")
    if kv["signature"] != "key_id= alg_id= value=":
        raise Bad("signature line is reserved and empty in slice 1")
    if "date" in kv and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", kv["date"]):
        raise Bad("date only")
    return int(kv["size"]), kv["head"]


def _read(path):
    with open(path, "rb") as f:
        return f.read()


# ---------- the checks ----------
def verify(record, witness=None, side=None, heads=()):
    fails, info = [], []

    def fail(kind, line=None, seq=None, **where):
        fails.append({"kind": kind, "line": line, "seq": seq, "where": where})

    raw = _read(record)
    parts = raw.split(b"\n")
    tail = parts.pop()
    chain = []
    if tail:
        fail("TORN-TAIL", line=len(parts) + 1, bytes_after_last_line=len(tail))
    entries = []
    for i, lb in enumerate(parts, 1):
        try:
            e = strict_load(lb)
        except (Bad, ValueError, UnicodeDecodeError):
            fail("NOT-PARSEABLE", line=i)
            continue
        if not isinstance(e, dict):
            fail("NOT-AN-ENTRY", line=i)
            continue
        probs = schema_problems(e)
        if probs:
            fail("SCHEMA", line=i, seq=e.get("seq"), problems=probs)
            if set(probs) & {"field set differs", "seq", "hash text", "detail"}:
                continue
        try:
            if canon(e).encode("ascii") != lb:
                fail("NOT-CANONICAL", line=i, seq=e["seq"])
            body = {k: v for k, v in e.items() if k != "entry_hash"}
            if sha(canon(body).encode("ascii")) != e["entry_hash"]:
                fail("ENTRY-HASH-MISMATCH", line=i, seq=e["seq"])
        except Bad as x:
            fail("NOT-CANONICAL", line=i, seq=e.get("seq"), why=str(x))
        entries.append((i, e))

    # order comes from the sequence number, never the clock (M1)
    allseqs = [e["seq"] for _, e in entries]
    seen, maxseen = set(), 0
    for idx, (i, e) in enumerate(entries):
        s = e["seq"]
        expected = maxseen + 1
        if s in seen:
            fail("SEQUENCE-DUPLICATE", line=i, seq=s, note="an inserted line shares this number")
        elif s != expected:
            later = set(allseqs[idx + 1:])
            if s > expected and expected not in later:
                missing = [m for m in range(expected, s) if m not in later]
                fail("SEQUENCE-GAP", line=i, seq=missing[0], missing=missing, found=s)
            else:
                fail("SEQUENCE-OUT-OF-ORDER", line=i, seq=s, expected=expected,
                     note="first misplaced sequence number")
        if idx == 0:
            if s != 1 or e["entry_type"] != "GENESIS" or e["prev_hash"] != ZERO:
                fail("GENESIS", line=i, seq=s)
        elif e["prev_hash"] != entries[idx - 1][1]["entry_hash"]:
            fail("PREV-HASH-LINK-BROKEN", line=i, seq=s)
        seen.add(s)
        maxseen = max(maxseen, s)
    # STOPCODE: the code on each STOP, RELEASE and COPY-MISSED entry, by the lot that governs it
    s1_form, lot = [], None
    for i, e in entries:
        if e["entry_type"] in ("GENESIS", "SESSION-START"):
            lots = e["detail"].get("lots")
            lot = lots.get("recorder_build") if isinstance(lots, dict) else None
        kind, note = code_check(e, lot == S1_WRITER_BUILD)
        if kind:
            fail(kind, line=i, seq=e["seq"], entry_type=e["entry_type"])
        if note:
            s1_form.append("at seq %d, line %d: %s; written under the S1 writer build; reported,"
                           " not a fail; not rewritten (SC-5)" % (e["seq"], i, note))
    fails.sort(key=lambda f: (f["line"] is None, f["line"] or 0))
    chain_fail_count = len(fails)

    head_by_seq = {}
    for _, e in entries:
        head_by_seq.setdefault(e["seq"], e["entry_hash"])
    last_seq = entries[-1][1]["seq"] if entries else 0

    # checkpoint copies against the record (M6, M8)
    ck, beside = {}, {}  # RULE B (V1): beside copies are kept apart from base copies
    if witness is not None:
        if not os.path.isdir(witness):
            info.append("witness folder absent")
        else:
            for name in sorted(os.listdir(witness)):
                m = CKPT_RE.match(name) or BESIDE_RE.match(name)  # RULE B (V1)
                if not m:
                    info.append("not a checkpoint name, ignored: " + name)
                    continue
                try:
                    size, head = parse_ckpt_text(_read(os.path.join(witness, name)))
                except Bad as x:
                    fail("CHECKPOINT-MALFORMED", file=name, why=str(x))
                    continue
                if int(m.group(1)) != size:
                    fail("CHECKPOINT-MALFORMED", file=name, why="name and size differ")
                    continue
                if m.re is BESIDE_RE:  # RULE B (V1)
                    beside[(size, int(m.group(2)))] = (name, head)
                    continue
                ck[size] = (name, head)
    sizes = sorted(ck)
    beyond = [s for s in sizes if s > last_seq]
    if beyond:
        name = ck[beyond[-1]][0]
        fail("RECORD-SHORTER-THAN-CHECKPOINT", seq=last_seq, last_good_seq=last_seq,
             checkpoint_size=beyond[-1], file=name, also_beyond=len(beyond) - 1)
    # RULE B (V2, WB-2 (b)): a wrong copy is answered when, for its due_seq, the record holds a
    # COPY-MISSED with cause readback-mismatch, then a SELF-TEST FAIL, then a RESTART-CAUSE with
    # decider paddy for that FAIL; one such answer for each wrong file of that due_seq.
    first_rm, st_fail, answered = {}, set(), set()
    for _, e in entries:
        d = e["detail"]
        if (e["entry_type"] == "COPY-MISSED" and d.get("cause") == "readback-mismatch"
                and is_int(d.get("due_seq"))):
            first_rm.setdefault(d["due_seq"], e["seq"])
        elif e["entry_type"] == "SELF-TEST" and d.get("result") == "FAIL":
            st_fail.add(e["seq"])
        elif (e["entry_type"] == "RESTART-CAUSE" and e["decider"] == "paddy"
              and is_int(d.get("halt_seq")) and d["halt_seq"] in st_fail and e["seq"] > d["halt_seq"]):
            answered.add(d["halt_seq"])
    wrong, kept = {}, []
    prev = 0
    for s in sizes:
        if s > last_seq:
            break
        if head_by_seq.get(s) != ck[s][1]:
            wrong.setdefault(s, []).append((ck[s][0], "%d-%d" % (prev + 1, s)))
        prev = s
    for s, k in sorted(beside):
        name, head = beside[(s, k)]
        if head_by_seq.get(s) == head:
            info.append("beside copy %s matches the record at seq %d" % (name, s))  # RULE B (V3)
            continue
        low = max([x for x in sizes if x < s and x <= last_seq] or [0])
        wrong.setdefault(s, []).append((name, "%d-%d" % (low + 1, s)))
    for s in sorted(wrong):
        n_ans = sum(1 for f in answered if f > first_rm[s]) if s in first_rm else 0
        for j, (name, covers) in enumerate(wrong[s]):
            if j < n_ans:
                kept.append("file=%s due_seq=%d covers=%s" % (name, s, covers))
            else:
                fail("RECORD-DOES-NOT-MATCH-CHECKPOINT", seq=s, file=name, covers=covers)
    session, due = 0, []
    for _, e in entries:
        if e["entry_type"] == "SESSION-START":
            session += 1
        if e["entry_type"] in ("SESSION-START", "SESSION-END") or e["seq"] % EVERY == 0:
            if not due or due[-1][0] != e["seq"]:
                due.append((e["seq"], session))
    missed = set()
    for _, e in entries:
        if e["entry_type"] == "COPY-MISSED" and is_int(e["detail"].get("due_seq")):
            missed.add(e["detail"]["due_seq"])
    copy_missed_accounted = 0
    if witness is not None and os.path.isdir(witness):
        for s, sess in due:
            if s in ck:
                continue
            if s in missed:
                copy_missed_accounted += 1
                info.append("copy due at seq %d is accounted for by a COPY-MISSED entry" % s)
                continue
            fail("CHECKPOINT-COPY-MISSING-UNACCOUNTED", seq=s, session=sess,
                 expected_file="ckpt-%08d.txt" % s)

    # earlier published heads (7.2): the only defence against a whole-chain rebuild (T1c)
    for hp in heads:
        try:
            size, head = parse_ckpt_text(_read(hp))
        except Bad as x:
            fail("PUBLISHED-HEAD-MALFORMED", file=os.path.basename(hp), why=str(x))
            continue
        if size > last_seq:
            fail("RECORD-SHORTER-THAN-PUBLISHED-HEAD", seq=last_seq, head_size=size,
                 file=os.path.basename(hp))
        elif head_by_seq.get(size) != head:
            fail("PUBLISHED-HEAD-MISMATCH", seq=size, file=os.path.basename(hp))
        else:
            info.append("published head at seq %d matches" % size)

    # GAP entries: counted, never hidden; torn-tail GAPs must name a matching side file (5.4)
    named = set()
    for i, e in entries:
        if e["entry_type"] != "GAP" or set(e["detail"]) != GAP_KEYS:
            continue
        d = e["detail"]
        if d["gap_cause"] == "torn-tail":
            name = d["side_file"]
            named.add(name)
            if not isinstance(name, str) or name != "torn-after-%08d.bin" % d["after_seq"]:
                fail("GAP-SIDE-FILE-NAME", line=i, seq=e["seq"])
                continue
            p = os.path.join(side, name) if side else None
            if p is None or not os.path.isfile(p):
                fail("GAP-SIDE-FILE-MISSING", line=i, seq=e["seq"], side_file=name)
                continue
            b = _read(p)
            if len(b) != d["byte_count"] or sha(b) != d["side_file_sha256"]:
                fail("GAP-SIDE-FILE-MISMATCH", line=i, seq=e["seq"], side_file=name)
                continue
            info.append("GAP at seq %d: torn tail after seq %d, %d bytes kept in side file %s"
                        % (e["seq"], d["after_seq"], d["byte_count"], name))
        elif d["gap_cause"] == "timeout":
            tie = "tied to approval %s" % e["approval_id"] if e["approval_id"] else "untied"
            info.append("GAP at seq %d: timeout, mark %s, %s; read as HALTED_EFFECT_UNKNOWN"
                        " (interim rule, spec 5.2 and 6.1)" % (e["seq"], e["mark"], tie))
        else:
            info.append("GAP at seq %d: cause %s" % (e["seq"], d["gap_cause"]))
    if side and os.path.isdir(side):
        for name in sorted(os.listdir(side)):
            if name not in named:
                info.append("side file no GAP names (optional check, BF-10; not a failure): "
                            + name)

    def n(t, field=None, value=None):
        return sum(1 for _, e in entries if e["entry_type"] == t
                   and (field is None or e[field] == value))
    counts = {"ALLOW": n("INTENT", "decision", "ALLOW"), "REFUSE": n("REFUSE"), "HOLD": 0,
              "STOP": n("STOP"), "RELEASE": n("RELEASE"), "cancelled, no answer": 0,
              "cancelled, STOP": 0, "cancelled, RELEASE": 0, "GAP": n("GAP")}
    also = {"entries": len(entries), "sessions": n("SESSION-START"), "OUTCOME": n("OUTCOME"),
            "COPY-MISSED": n("COPY-MISSED"), "copy-missed accounted": copy_missed_accounted,
            "SELF-TEST-FAILED": n("SELF-TEST", "reason_code", "SELF-TEST-FAILED"),
            "checkpoint copies checked": len(sizes), "checkpoint copies due": len(due),
            "published heads checked": len(heads), "S1-form records": len(s1_form),
            "STOP HUMAN-STOP": n("STOP", "reason_code", "HUMAN-STOP"),
            "STOP POLICY-SAFE-STOP": n("STOP", "reason_code", "POLICY-SAFE-STOP"),
            "RELEASE RELEASE": n("RELEASE", "reason_code", "RELEASE"),
            "COPY-MISSED no code": n("COPY-MISSED", "reason_code", None)}
    first = fails[0] if fails else None
    rep = {"counts": counts, "also": also, "fails": fails, "info": info,
           "result": "FAIL" if fails else ("PASS WITH KEPT WRONG COPY" if kept else "PASS"),
           "first": first, "s1_form": s1_form,
           "chain_fail_count": chain_fail_count,
           "verifier_build": sha(_read(os.path.abspath(__file__)))}
    if kept:  # RULE B (V2, V4): the kept wrong copies, reported on every run
        rep["kept"] = kept
    return rep


def render(rep):
    c = rep["counts"]
    out = ["counts: " + "; ".join("%s=%d" % (k, c[k]) for k in c),
           "also: " + "; ".join("%s=%d" % (k, v) for k, v in rep["also"].items())]
    for f in rep["fails"]:
        w = ", ".join("%s=%s" % (k, f["where"][k]) for k in sorted(f["where"]))
        out.append("FAIL %s at seq %s, line %s%s" % (f["kind"], f["seq"], f["line"],
                                                    (" (" + w + ")") if w else ""))
    for s in rep.get("kept", ()):  # RULE B (V2)
        out.append("KEPT-WRONG-COPY " + s)
    for s in rep["info"]:
        out.append("INFO " + s)
    for s in rep["s1_form"]:
        out.append("S1-FORM " + s)
    if rep["first"]:
        f = rep["first"]
        out.append("RESULT: FAIL (first: %s at seq %s, line %s)" % (f["kind"], f["seq"], f["line"]))
    elif rep.get("kept"):  # RULE B (V4): never plain PASS while a wrong copy is kept
        out.append("RESULT: PASS WITH KEPT WRONG COPY (%d)" % len(rep["kept"]))
    else:
        out.append("RESULT: PASS")
    out.append("verifier_build: " + rep["verifier_build"])
    return "\n".join(out) + "\n"


def fingerprints(path):
    """RC-41: recompute each action fingerprint from its six inputs, independently."""
    with open(path, "r", encoding="ascii") as f:
        sets = json.load(f)
    lines = []
    for k, inputs in enumerate(sets):
        try:
            if not isinstance(inputs, dict) or set(inputs) != FP_NAMES:
                raise Bad("not the six inputs")
            lines.append("%d %s" % (k, sha(canon(inputs).encode("ascii"))))
        except Bad as x:
            lines.append("%d REJECTED %s" % (k, x))
    return "\n".join(lines) + "\n"


def main(argv):
    args = argv[1:]
    opts = {"--record": None, "--witness": None, "--side": None, "--fingerprint": None}
    heads, quiet, as_json = [], False, False
    i = 0
    while i < len(args):
        a = args[i]
        if a in opts and i + 1 < len(args):
            opts[a] = args[i + 1]
            i += 2
        elif a == "--published-head" and i + 1 < len(args):
            heads.append(args[i + 1])
            i += 2
        elif a == "--quiet":
            quiet, i = True, i + 1
        elif a == "--json":
            as_json, i = True, i + 1
        else:
            sys.stderr.write("usage: fr_verify_stopcode.py --record FILE [--witness DIR] [--side DIR]"
                             " [--published-head FILE]... [--json] [--quiet]"
                             " | --fingerprint FILE\n")
            return 2
    if opts["--fingerprint"]:
        sys.stdout.write(fingerprints(opts["--fingerprint"]))
        return 0
    if not opts["--record"]:
        return main([argv[0], "--help"])
    rep = verify(opts["--record"], opts["--witness"], opts["--side"], heads)
    if as_json:
        sys.stdout.write(json.dumps(rep, sort_keys=True) + "\n")
    elif not quiet:
        sys.stdout.write(render(rep))
    elif rep.get("kept"):  # RULE B (V4): --quiet still prints the kept wrong copies and the result
        sys.stdout.write("".join(x + "\n" for x in render(rep).splitlines()
                                 if x.startswith(("KEPT-WRONG-COPY ", "RESULT"))))
    if rep["result"] == "PASS WITH KEPT WRONG COPY":  # RULE B (V4): exit 3
        return 3
    return 0 if rep["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
