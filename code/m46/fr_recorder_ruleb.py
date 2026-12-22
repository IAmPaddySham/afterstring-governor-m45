#!/usr/bin/env python3
"""Afterstring Module 4.6 flight recorder: S1-FORMAT candidate writer (synthetic entries only).

BF-12 copy, a candidate for Paddy, built from the recorder of record (fr_recorder_probefix.py, 057c5822...6502).
It decides nothing. The target digest is made by the caller with keyed_digest under a test key; the recorder is
given only the key ID and writes it in SESSION-START (keyed_hash_key_id). The action hash stays plain SHA-256.
--demo-entry stays plain and writes no record. See FORMAT_CANDIDATE.md.

Rules kept here: standard library only; no real key (a test key only, held by the caller), no keychain, no signing; no network;
files are created exclusively (O_EXCL) or appended (O_APPEND), never overwritten;
every write the gate waits on is flushed with fcntl F_FULLFSYNC (BF-7, set) and each
flush call and its result is handed to the harness logger (RC-45).
The only removal of bytes is the torn-tail trim of spec 5.4, after the side file is durable.
"""
import fcntl
import hashlib
import hmac
import json
import os
import subprocess
import sys
import time

SCHEMA = 1
ZERO_HASH = "0" * 64
ORIGIN = "afterstring-4.6-slice1-synthetic"
CKPT_EVERY = 100
NOT_RECOGNISED = "APPROVAL-NOT-RECOGNISED"
MAIN_NAME = "record.jsonl"
MARKER_NAME = "gap-owed.log"
# REWORK (BF-13, DC-7): the fixed list of RESTART-CAUSE words, set by Paddy in his own hand at
# line 108 of the recorder rework brief (12 Dec 2026, 6:24 AM PST; logbook entry 23). The plain
# meaning of each word is as written there. There is no unknown word: a cause that cannot be named
# keeps the recorder locked. No default cause. The Builder does not choose or change this list.
RESTART_CAUSE_WORDS = ("disk-full", "record-damaged", "power-loss", "hardware-fault",
                       "software-fault", "operator-error")

# BF-2 candidate: every entry type carries every one of these fields; unused ones are null.
FIELDS = ("approval_id", "decider", "decision", "detail", "entry_type", "fingerprint",
          "mark", "mono_ms", "policy_rule_id", "prev_hash", "reason_code", "schema",
          "seq", "target_digest", "wall_time")
ENTRY_TYPES = ("GENESIS", "SESSION-START", "SELF-TEST", "INTENT", "OUTCOME", "REFUSE",
               "STOP", "RELEASE", "GAP", "COPY-MISSED", "HALT", "RESTART-CAUSE", "SESSION-END")
GAP_DETAIL_KEYS = ("after_seq", "byte_count", "gap_cause", "side_file", "side_file_sha256")
FP_INPUTS = ("who", "operation", "target_and_destination", "parameters", "tool_version",
             "policy_version")

_FULLFSYNC = getattr(fcntl, "F_FULLFSYNC", 51)  # 51 is the macOS value in sys/fcntl.h


class RecorderHalt(Exception):
    """A write the gate waits on failed: the gate halts (spec 5.1 step 5)."""


class SelfTestFailed(Exception):
    """The session-start self-test failed: no actions (spec M4, 5.2)."""


class RestartRefused(SelfTestFailed):
    """REWORK (BF-13, DC-8): the latest halt in the record has no RESTART-CAUSE; nothing is written."""


def _guard_approval_id(approval_id):
    """REWORK (OI-31 guard, DC-10): a caller-supplied approval ID may not be spelled as the
    not-on-file mark, exactly or after trimming spaces and ignoring case. A plain error before any
    write; no halt. This guard does not show what the real gate issues (DC-11; OI-31 stays open)."""
    if isinstance(approval_id, str) and approval_id.strip().casefold() == NOT_RECOGNISED.casefold():
        raise ValueError("approval ID spelled as the not-on-file mark: refused (OI-31 guard)")


# ---------- BF-1: bytes ----------
def _no_floats(v):
    if isinstance(v, float):
        raise ValueError("floating-point numbers are not allowed (M1)")
    if isinstance(v, dict):
        for k, x in v.items():
            if not isinstance(k, str):
                raise ValueError("object keys must be strings")
            _no_floats(x)
    elif isinstance(v, list):
        for x in v:
            _no_floats(x)
    elif v is None or isinstance(v, (bool, int, str)):
        return
    else:
        raise ValueError("type not allowed: %s" % type(v).__name__)


def encode(obj):
    """BF-1 candidate: sorted keys, no whitespace, ASCII only (\\uXXXX escapes), no floats."""
    _no_floats(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def entry_hash(entry):
    """BF-15 candidate: SHA-256 over encode(entry without entry_hash), lowercase hex."""
    body = {k: v for k, v in entry.items() if k != "entry_hash"}
    return hashlib.sha256(encode(body)).hexdigest()


def line_bytes(entry):
    """The on-disk line: encode(entry with entry_hash) plus one LF. The LF is not hashed."""
    return encode(entry) + b"\n"


def fingerprint(inputs):
    """Action fingerprint (spec 6.1, RC-41): SHA-256 over the M1 encoding, lowercase hex."""
    if tuple(sorted(inputs)) != tuple(sorted(FP_INPUTS)):
        raise ValueError("fingerprint needs exactly the six inputs")
    return hashlib.sha256(encode(inputs)).hexdigest()


def keyed_digest(key, content):
    """BF-12: keyed digest of the content, 64 lowercase hex. The caller holds the key."""
    return hmac.new(key, content, hashlib.sha256).hexdigest()


def checkpoint_name(size):
    return "ckpt-%08d.txt" % size


def beside_name(size, k):
    """RULE B (R1, D2): the name of the K-th beside copy for size SIZE, K = 1, 2, ..."""
    return "ckpt-%08d.r%d.txt" % (size, k)


def side_file_name(after_seq):
    """BF-10 candidate: named for the sequence the torn bytes followed."""
    return "torn-after-%08d.bin" % after_seq


def checkpoint_text(size, head):
    """BF-3 candidate: fixed ASCII lines, LF endings, no clock time; signature line reserved."""
    return ("afterstring-4.6-checkpoint 1\n"
            "origin: %s\n"
            "size: %d\n"
            "head: %s\n"
            "signature: key_id= alg_id= value=\n" % (ORIGIN, size, head)).encode("ascii")


def synthetic_clock(seq):
    """Wall time as asserted (M2), synthetic and fixed so runs repeat byte for byte."""
    t = 20 * 3600 + seq
    return "2026-12-10T%02d:%02d:%02dZ" % (t // 3600 % 24, t // 60 % 60, t % 60)


# ---------- durable writes (BF-7, set: F_FULLFSYNC) ----------
class Flusher:
    """Flushes with fcntl F_FULLFSYNC on macOS and hands each call and result to a logger."""

    def __init__(self, logger=None):
        self.logger = logger
        self.mode = "F_FULLFSYNC" if sys.platform == "darwin" else "fsync-not-macos"

    def flush_fd(self, fd, target, label):
        t0 = time.monotonic_ns()
        err = None
        try:
            if self.mode == "F_FULLFSYNC":
                fcntl.fcntl(fd, _FULLFSYNC)
            else:
                os.fsync(fd)
        except OSError as e:
            err = e
        us = (time.monotonic_ns() - t0) // 1000
        if self.logger is not None:
            self.logger({"call": self.mode, "cmd": _FULLFSYNC if self.mode == "F_FULLFSYNC" else None,
                         "target": target, "label": label,
                         "result": "ok" if err is None else "error errno=%d" % err.errno,
                         "elapsed_us": us})
        if err is not None:
            raise RecorderHalt("flush failed: %s" % label)

    def flush_dir(self, path, label):
        fd = os.open(path, os.O_RDONLY)
        try:
            self.flush_fd(fd, "dir", label)
        finally:
            os.close(fd)


def _write_all_once(fd, data, label):
    n = os.write(fd, data)
    if n != len(data):
        raise RecorderHalt("short write: %s" % label)


def make_dir(path, flusher, label):
    os.mkdir(path)
    flusher.flush_dir(os.path.dirname(os.path.abspath(path)), "dir-create " + label)


def create_durable(path, data, flusher, label):
    """Create a new file (never overwrite), write, flush file, then flush its folder."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        _write_all_once(fd, data, label)
        flusher.flush_fd(fd, "file", label)
    finally:
        os.close(fd)
    flusher.flush_dir(os.path.dirname(os.path.abspath(path)), "dir " + label)


def append_durable(path, data, flusher, label, create=False):
    flags = os.O_WRONLY | os.O_APPEND
    new = create and not os.path.exists(path)
    if new:
        flags |= os.O_CREAT | os.O_EXCL
    fd = os.open(path, flags, 0o644)
    try:
        _write_all_once(fd, data, label)
        flusher.flush_fd(fd, "file", label)
    finally:
        os.close(fd)
    if new:
        flusher.flush_dir(os.path.dirname(os.path.abspath(path)), "dir " + label)


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def lot_hashes(recorder_path, verifier_path):
    """M2 lot fields (synthetic gate policy and config; real build hashes of the two files)."""
    config = {"ckpt_every": CKPT_EVERY, "origin": ORIGIN, "schema": SCHEMA}
    return {"config": hashlib.sha256(encode(config)).hexdigest(),
            "gate_policy": hashlib.sha256(b"synthetic-gate-policy-1").hexdigest(),
            "recorder_build": hashlib.sha256(_read(recorder_path)).hexdigest(),
            "verifier_build": hashlib.sha256(_read(verifier_path)).hexdigest()}


# ---------- the recorder ----------
class Recorder:
    """One synthetic record set under root: record/record.jsonl (the main chain), witness/
    (a stand-in for afterstring-4.6-checkpoints; never the real SSD), side/ (torn-tail side
    files, BF-10), failpath/gap-owed.log (the GAP-owed marker, BF-8), selftest/ (BF-4)."""

    def __init__(self, root, verifier_path, flusher, clock=synthetic_clock):
        self.root = root
        self.main = os.path.join(root, "record", MAIN_NAME)
        self.witness = os.path.join(root, "witness")
        self.side = os.path.join(root, "side")
        self.failpath = os.path.join(root, "failpath")
        self.marker = os.path.join(self.failpath, MARKER_NAME)
        self.selftest = os.path.join(root, "selftest")
        self.verifier_path = verifier_path
        self.flusher = flusher
        self.clock = clock
        self.last_seq = 0
        self.last_hash = None
        self.sessions = 0
        self.in_session = False
        self.halted = False
        self.ckpt_log = []
        self.carry_log = []  # REWORK (BF-6): one line per owed copy per start
        self._readback = _read  # REWORK (BF-6): the witness read-back; a test may put a made-up fault here

    @classmethod
    def create(cls, root, verifier_path, flusher, key_id, clock=synthetic_clock):
        r = cls(root, verifier_path, flusher, clock)
        r.key_id = key_id
        make_dir(root, flusher, "root")
        for d in ("record", "witness", "side", "failpath", "selftest"):
            make_dir(os.path.join(root, d), flusher, d)
        lots = lot_hashes(os.path.abspath(__file__), verifier_path)
        e = r._build("GENESIS", {"lots": lots, "origin": ORIGIN}, prev=ZERO_HASH, seq=1)
        create_durable(r.main, line_bytes(e), flusher, "main seq=1 GENESIS")
        r.last_seq, r.last_hash = 1, e["entry_hash"]
        return r

    @classmethod
    def open(cls, root, verifier_path, flusher, key_id, clock=synthetic_clock):
        r = cls(root, verifier_path, flusher, clock)
        r.key_id = key_id
        r._recover_torn_tail()
        r._load()
        r._write_owed_gaps()
        return r

    def _load(self):
        lines = _read(self.main).split(b"\n")[:-1]
        entries = [json.loads(lb.decode("ascii")) for lb in lines]
        self.last_seq = entries[-1]["seq"]
        self.last_hash = entries[-1]["entry_hash"]
        self.sessions = sum(1 for e in entries if e["entry_type"] == "SESSION-START")

    # REWORK (BF-13, DC-8): the waiting state is read from the record, so it holds after a restart
    def _entries(self):
        return [json.loads(lb.decode("ascii")) for lb in _read(self.main).split(b"\n")[:-1]]

    def waiting_halt(self):
        """The seq of the latest SELF-TEST FAIL or HALT that no RESTART-CAUSE after it answers, or None."""
        waiting = None
        for e in self._entries():
            # F5 (D8): waiting_halt also reads HALT entries
            if (e["entry_type"] == "SELF-TEST" and e["detail"].get("result") == "FAIL") or e["entry_type"] == "HALT":
                waiting = e["seq"]
            elif (e["entry_type"] == "RESTART-CAUSE" and waiting is not None
                  and e["detail"].get("halt_seq") == waiting):
                waiting = None
        return waiting

    # spec 5.4 order (v2.9, D3/D4): copy, make durable, hash, marker, trim, GAP, clear marker
    def _recover_torn_tail(self):
        raw = _read(self.main)
        if not raw or raw.endswith(b"\n"):
            return
        cut = raw.rfind(b"\n") + 1
        if cut == 0:
            raise RecorderHalt("no complete line before the torn bytes")
        tail = raw[cut:]
        last = json.loads(raw[:cut].split(b"\n")[-2].decode("ascii"))
        after = last["seq"]
        name = side_file_name(after)
        side_path = os.path.join(self.side, name)
        # F1 (D1, D2): reuse existing side file when bytes match torn tail; fail closed if they differ
        if os.path.exists(side_path):
            if _read(side_path) != tail:
                raise RecorderHalt("existing side file differs from the torn tail: recovery refused")
        else:
            create_durable(side_path, tail, self.flusher, "side " + name)
        h = hashlib.sha256(_read(side_path)).hexdigest()
        owed = {"after_seq": after, "byte_count": len(tail), "gap_cause": "torn-tail",
                "side_file": name, "side_file_sha256": h}
        self._marker("OWED", owed)
        fd = os.open(self.main, os.O_WRONLY)
        try:
            os.ftruncate(fd, cut)
            self.flusher.flush_fd(fd, "file", "main trim torn tail after seq=%d" % after)
        finally:
            os.close(fd)

    def _marker(self, state, owed):
        """BF-8 candidate: an append-only marker log on the failure path; OWED then CLEARED."""
        rec = {"owed": owed, "state": state}
        append_durable(self.marker, encode(rec) + b"\n", self.flusher, "marker " + state,
                       create=True)

    def _owed_open(self):
        if not os.path.exists(self.marker):
            return []
        states, order = {}, []
        for lb in _read(self.marker).split(b"\n")[:-1]:
            rec = json.loads(lb.decode("ascii"))
            key = encode(rec["owed"])
            if key not in states:
                order.append(key)
            states[key] = (rec["state"], rec["owed"])
        return [states[k][1] for k in order if states[k][0] == "OWED"]

    def _write_owed_gaps(self):
        # F2 (D3): skip writing a second GAP when the record already holds a matching GAP
        for owed in self._owed_open():
            already = any(
                e["entry_type"] == "GAP" and e["detail"] == owed
                for e in self._entries()
            )
            if not already:
                self._append("GAP", dict(owed), reason_code="GAP")
            self._marker("CLEARED", owed)

    def _build(self, entry_type, detail, prev=None, seq=None, **kw):
        if entry_type not in ENTRY_TYPES:
            raise ValueError("unknown entry type")
        e = {k: None for k in FIELDS}
        for k, v in kw.items():
            if k not in FIELDS or k in ("detail", "entry_type", "prev_hash", "schema", "seq",
                                        "wall_time"):
                raise ValueError("field not settable: %s" % k)
            e[k] = v
        e["schema"] = SCHEMA
        e["seq"] = self.last_seq + 1 if seq is None else seq
        e["prev_hash"] = self.last_hash if prev is None else prev
        e["entry_type"] = entry_type
        e["detail"] = detail
        e["wall_time"] = self.clock(e["seq"])
        e["entry_hash"] = entry_hash(e)
        return e

    def _append(self, entry_type, detail, **kw):
        if self.halted:
            raise RecorderHalt("recorder halted")
        e = self._build(entry_type, detail, **kw)
        try:
            append_durable(self.main, line_bytes(e), self.flusher,
                           "main seq=%d %s" % (e["seq"], entry_type))
        except (OSError, RecorderHalt) as exc:
            self.halted = True
            # F3 (D4, D5): write OWED marker with gap_cause "flush-failed" on STOP or RELEASE failure before raising
            if entry_type in ("STOP", "RELEASE"):
                owed = {"after_seq": self.last_seq, "byte_count": None,
                        "gap_cause": "flush-failed", "side_file": None,
                        "side_file_sha256": None}
                try:
                    self._marker("OWED", owed)
                except (OSError, RecorderHalt):
                    pass
            raise RecorderHalt(str(exc))
        self.last_seq, self.last_hash = e["seq"], e["entry_hash"]
        if entry_type in ("SESSION-START", "SESSION-END") or e["seq"] % CKPT_EVERY == 0:
            self._checkpoint()
        return e["seq"], e["entry_hash"]

    def _checkpoint(self):
        """M6: copy at session start, session end and every 100 entries; read back; hash-check.
        REWORK (BF-6, DC-4, DC-5): one retry for a failed copy or a read-back mismatch, none for an
        absent witness; then one COPY-MISSED with the cause of the last attempt, and carry on; no
        loop, no pause, no halt. A file already there is judged by its bytes, never by its
        existence, and is never overwritten or removed."""
        size, head = self.last_seq, self.last_hash
        name = checkpoint_name(size)
        path = os.path.join(self.witness, name)
        data = checkpoint_text(size, head)
        if os.path.exists(path) and _read(path) == data:
            return
        if not os.path.isdir(self.witness):
            cause = "absent"
        else:
            cause = self._witness_attempt(path, data, name, "")
            if cause is not None:
                cause = self._witness_attempt(path, data, name, "retry ")
        if cause is not None:
            # STOPCODE: COPY-MISSED carries no reason code (spec L368, L3955; 4.5 L1932; QA L5221)
            self._append("COPY-MISSED", {"cause": cause, "due_seq": size})

    def _witness_attempt(self, path, data, name, kind):
        """REWORK (BF-6): one attempt. With no file there, write the copy (O_EXCL, never over a
        file). With a file there, read it once more (DC-5: the retry after a read-back mismatch is
        one more read of the same file). Each attempt is one flush-log line on the witness file.
        Returns None if the bytes are right, else the cause word of this attempt."""
        try:
            if os.path.exists(path):
                fd = os.open(path, os.O_RDONLY)
                try:
                    self.flusher.flush_fd(fd, "file", "witness %sconfirm %s" % (kind, name))
                finally:
                    os.close(fd)
            else:
                create_durable(path, data, self.flusher, "witness %s%s" % (kind, name))
            back = hashlib.sha256(self._readback(path)).hexdigest()
            match = back == hashlib.sha256(data).hexdigest()
            self.ckpt_log.append({"name": name, "readback_match": match})
            return None if match else "readback-mismatch"
        except (OSError, RecorderHalt):
            return "copy-failed"

    def _carry_owed_copies(self):
        """REWORK (BF-6, DC-2, DC-3): at a session start, after the self-test passes and before
        SESSION-START. A copy that a COPY-MISSED names is owed unless the witness holds a file with
        the bytes the chain gives (owed by bytes, never by existence). One attempt per owed copy per
        start; success writes nothing new; failure writes one fresh COPY-MISSED for the same due_seq
        with its cause, and the start goes on. The copy is rebuilt from the record alone: the
        checkpoint text needs only the size and the head the chain gives for due_seq."""
        heads, owed = {}, []
        for e in self._entries():
            heads.setdefault(e["seq"], e["entry_hash"])
            if e["entry_type"] == "COPY-MISSED" and e["detail"]["due_seq"] not in owed:
                owed.append(e["detail"]["due_seq"])
        for s in owed:
            name = checkpoint_name(s)
            path = os.path.join(self.witness, name)
            if s not in heads:
                cause = "copy-failed"
            else:
                data = checkpoint_text(s, heads[s])
                if os.path.exists(path) and _read(path) == data:
                    continue
                if not os.path.isdir(self.witness):
                    cause = "absent"
                elif os.path.exists(path):
                    # RULE B (R2, D2, D3, WB-6): the wrong file is kept as it is. Walk the beside names in
                    # order while each exists; one with the right bytes ends the carry and nothing is
                    # written. Otherwise one attempt at the first free beside name, by _witness_attempt.
                    k, ended = 1, False
                    while os.path.exists(os.path.join(self.witness, beside_name(s, k))):
                        if self._readback(os.path.join(self.witness, beside_name(s, k))) == data:
                            ended = True
                            break
                        k += 1
                    if ended:
                        continue
                    rname = beside_name(s, k)
                    cause = self._witness_attempt(os.path.join(self.witness, rname), data, rname, "carry ")
                else:
                    cause = self._witness_attempt(path, data, name, "carry ")
            self.carry_log.append({"due_seq": s, "result": cause or "copy made"})
            if cause is not None:
                self._append("COPY-MISSED", {"cause": cause, "due_seq": s})

    # ---------- session life (spec 5.2) ----------
    def _self_test(self, n):
        """M4 candidate (BF-4): the test entry is written apart from the main chain, in selftest/,
        and read back; the whole chain and the checkpoint copies are checked by the separate
        verifier run as its own process (M8). Free-space floor: not run (F17). Signing key: not
        in slice 1."""
        probe = {"entry_type": "SELF-TEST-PROBE", "probe_of_seq": self.last_seq, "schema": SCHEMA,
                 "session": n}
        data = encode(probe) + b"\n"
        # PROBEFIX (DC-2 (a), Paddy 12 Dec 2026, 7:10 AM PST): the probe name takes the attempt number,
        # read from the record on disk: the count of SELF-TEST entries plus one. The session number n
        # stays in the entries and in the probe contents. No probe file is removed or overwritten.
        attempt = sum(1 for e in self._entries() if e["entry_type"] == "SELF-TEST") + 1
        p = os.path.join(self.selftest, "probe-s%04d.json" % attempt)
        create_durable(p, data, self.flusher, "selftest probe s%d" % n)
        if _read(p) != data:
            return False
        cmd = [sys.executable, "-I", "-B", self.verifier_path, "--record", self.main,
               "--witness", self.witness, "--side", self.side, "--quiet"]
        rc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        return rc in (0, 3)  # RULE B (R3, WB-2 (a)): 0 PASS, or 3 PASS WITH KEPT WRONG COPY; else FAIL

    def start_session(self):
        waiting = self.waiting_halt()
        if waiting is not None:
            # REWORK (BF-13, DC-8): no start while the latest halt has no cause entry; nothing written
            raise RestartRefused("halt at seq %d has no RESTART-CAUSE: start refused" % waiting)
        # F4 (D6): before self-test, record COPY-MISSED for any due witness copy missing and unnamed
        entries_now = self._entries()
        named_missed = set(
            e["detail"].get("due_seq") for e in entries_now if e["entry_type"] == "COPY-MISSED"
        )
        for e in entries_now:
            if e["entry_type"] in ("SESSION-START", "SESSION-END") or e["seq"] % CKPT_EVERY == 0:
                due_seq = e["seq"]
                if due_seq in named_missed:
                    continue
                wpath = os.path.join(self.witness, checkpoint_name(due_seq))
                if not os.path.exists(wpath):
                    cause = "absent" if not os.path.isdir(self.witness) else "copy-failed"
                    self._append("COPY-MISSED", {"cause": cause, "due_seq": due_seq})
                    named_missed.add(due_seq)
        n = self.sessions + 1
        if not self._self_test(n):
            # BF-5 candidate: the SELF-TEST entry carries SELF-TEST-FAILED alone (M4, OI-15 (1)).
            self._append("SELF-TEST", {"result": "FAIL", "session": n},
                         reason_code="SELF-TEST-FAILED")
            raise SelfTestFailed("session %d: no actions" % n)
        self._append("SELF-TEST", {"result": "PASS", "session": n})
        self._carry_owed_copies()  # REWORK (BF-6, DC-2): after the self-test passes, before SESSION-START
        self.sessions = n
        self.in_session = True
        lots = lot_hashes(os.path.abspath(__file__), self.verifier_path)
        return self._append("SESSION-START", {"checkpoint": checkpoint_name(self.last_seq + 1),
                                              "keyed_hash_key_id": self.key_id, "lots": lots, "session": n})

    def _need_session(self):
        if not self.in_session:
            raise RecorderHalt("no open session: no actions")

    def end_session(self):
        self._need_session()
        self.in_session = False
        return self._append("SESSION-END", {"checkpoint": checkpoint_name(self.last_seq + 1),
                                            "session": self.sessions})

    # ---------- decisions handed over by the test harness (standing in for the gate, L1) ----------
    def allow(self, approval_id, fp, target_digest, rule):
        """INTENT: the ALLOW entry; the approval is marked used in the same durable write."""
        _guard_approval_id(approval_id)  # REWORK (OI-31 guard, DC-10)
        self._need_session()
        return self._append("INTENT", {"approval_state": "USED"}, approval_id=approval_id,
                            decider="gate", decision="ALLOW", fingerprint=fp, mark="INTENT",
                            policy_rule_id=rule, target_digest=target_digest)

    def outcome(self, intent_seq, approval_id, fp, result):
        _guard_approval_id(approval_id)  # REWORK (OI-31 guard, DC-10)
        self._need_session()
        # F5 (D7, D8, D9): write HALT with OUTCOME-NOT-RECOGNISED, close session, return "FAILED"
        if result not in ("COMPLETED", "EFFECT-UNKNOWN"):
            self._append("HALT", {}, reason_code="OUTCOME-NOT-RECOGNISED")
            self.in_session = False
            return "FAILED"
        return self._append("OUTCOME", {"intent_seq": intent_seq, "result": result},
                            approval_id=approval_id, decider="gate", fingerprint=fp,
                            mark="OUTCOME")

    def refuse(self, approval_id, fp, target_digest, rule, reason):
        _guard_approval_id(approval_id)  # REWORK (OI-31 guard, DC-10)
        self._need_session()
        if not reason:
            raise ValueError("a REFUSE carries one reason code")
        aid = approval_id if approval_id is not None else NOT_RECOGNISED
        return self._append("REFUSE", {}, approval_id=aid, decider="gate", decision="REFUSE",
                            fingerprint=fp, policy_rule_id=rule, reason_code=reason,
                            target_digest=target_digest)

    def stop(self):
        # STOPCODE: a STOP Paddy makes carries HUMAN-STOP (spec L368, L384; 4.5 L1714; SC-2)
        return self._append("STOP", {}, decider="paddy", decision="STOP", reason_code="HUMAN-STOP")

    def release(self):
        # STOPCODE: RELEASE carries RELEASE (spec L368, L3955; 4.5 L1715; QA L5221)
        return self._append("RELEASE", {}, decider="paddy", decision="RELEASE", reason_code="RELEASE")

    # STOPCODE (SC-1, SC-2, set by Paddy 10 Dec 2026 5:20 PM PST): one separate entry point, used by
    # the test harness only, for a STOP the gate layer has already mapped from SAFE_TRANSITION
    # (spec L384, L4122; 4.5 L1722, L1791). The recorder maps no word itself; it writes the STOP it
    # is given. Identity keys come from the gate's message or are null; no new key. Not wired to
    # the real gate.
    GATE_STOP_KEYS = ("approval_id", "fingerprint", "policy_rule_id", "target_digest")

    def gate_stop(self, message):
        if not isinstance(message, dict) or message.get("decision") != "STOP":
            raise ValueError("gate_stop takes only a STOP the gate layer has already mapped")
        if set(message) - set(("decision",) + self.GATE_STOP_KEYS):
            raise ValueError("no new key: the message names a key outside the layout")
        ids = dict((k, message.get(k)) for k in self.GATE_STOP_KEYS)
        return self._append("STOP", {}, decider="gate", decision="STOP",
                            reason_code="POLICY-SAFE-STOP", **ids)

    def timeout_gap(self, mark, approval_id, after_seq):
        """A timeout GAP made from the common fields only: Mark and Approval ID (4.5 L1911)."""
        detail = {"after_seq": after_seq, "byte_count": None, "gap_cause": "timeout",
                  "side_file": None, "side_file_sha256": None}
        return self._append("GAP", detail, approval_id=approval_id, mark=mark, reason_code="GAP")

    # REWORK (BF-13, DC-7, DC-9): the cause entry. One word from the fixed list Paddy set and the
    # halt_seq it answers; decider paddy; no free text; no other field. It never invents a cause.
    def restart_cause(self, cause, halt_seq):
        if isinstance(halt_seq, bool) or not isinstance(halt_seq, int):
            raise ValueError("a RESTART-CAUSE names the halt_seq it answers")
        waiting = self.waiting_halt()
        if waiting is None:
            raise ValueError("no halt is waiting for a cause")
        if halt_seq != waiting:
            raise ValueError("halt_seq %d is not the halt waiting for a cause" % halt_seq)
        if not isinstance(cause, str) or cause not in RESTART_CAUSE_WORDS:
            raise ValueError("the cause must be one word from the fixed list; no free text, no default")
        return self._append("RESTART-CAUSE", {"cause": cause, "halt_seq": halt_seq}, decider="paddy")


def demo_entry():
    """One fixed synthetic INTENT entry, for the two-run byte and hash check (BF-1, BF-15)."""
    fp = fingerprint({"who": "synthetic-agent-1", "operation": "write",
                      "target_and_destination": "synthetic-sink-1",
                      "parameters": {"bytes": 12, "mode": "append"},
                      "tool_version": "synthetic-tool-1", "policy_version": "synthetic-policy-1"})
    e = {k: None for k in FIELDS}
    e.update({"approval_id": "appr-demo-1", "decider": "gate", "decision": "ALLOW",
              "detail": {"approval_state": "USED"}, "entry_type": "INTENT", "fingerprint": fp,
              "mark": "INTENT", "policy_rule_id": "rule-synthetic-1", "prev_hash": ZERO_HASH,
              "schema": SCHEMA, "seq": 7,
              "target_digest": hashlib.sha256(b"synthetic-target-demo").hexdigest(),
              "wall_time": synthetic_clock(7)})
    e["entry_hash"] = entry_hash(e)
    return e


def main(argv):
    if argv[1:] == ["--demo-entry"]:
        e = demo_entry()
        b = line_bytes(e)
        sys.stdout.write("line: " + b.decode("ascii"))
        sys.stdout.write("line_bytes: %d\n" % len(b))
        sys.stdout.write("line_sha256: " + hashlib.sha256(b).hexdigest() + "\n")
        sys.stdout.write("entry_hash: " + e["entry_hash"] + "\n")
        return 0
    sys.stderr.write("usage: fr_recorder.py --demo-entry (the recorder is a library for the tests)\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
