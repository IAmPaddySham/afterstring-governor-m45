"""Module 4.5 Slice 1 -- Governor-Local Durable Mini-WAL (Contract v0.2, Section 2).

Append-only canonical JSONL mini-WAL with macOS F_FULLFSYNC per line and
SHA-256 prev_hash -> entry_hash chaining.

Hard invariants:
  - gate_code == "PERMIT" is NEVER persisted (raises ValueError).
  - Any corrupt, truncated, or chain-broken tail fails closed into HALT.
  - Any open HOLD from a prior PID or boot_id expires immediately on replay
    (RECORDER_FAULT_OR_HANDSHAKE -> HALT; INPUT_WAIT_NON_HARM -> REFUSE).
  - Startup replay never calls cand2 and never auto-executes prior requests.
"""

from dataclasses import dataclass, field
import errno
import fcntl
import hashlib
import json
import os
import time
from typing import Any, Dict, List, Optional, Set, Tuple

SCHEMA_VERSION = 1
ZERO_HASH = "0" * 64
F_FULLFSYNC = getattr(fcntl, "F_FULLFSYNC", 51)

EVENT_TYPES = frozenset([
    "HOLD_ENTER",
    "HOLD_EXPIRE",
    "HALT_LATCH",
    "HALT_RESET",
    "HUMAN_WITHDRAWN",
    "REFUSE_ISSUED",
    "LATE_CONFIRMED_IGNORED",
    "T13_DEGRADED",
])

PERSISTED_GATE_CODES = frozenset(["HOLD", "HALT", "REFUSE"])

HOLD_CAUSE_CODES = frozenset([
    "RECORDER_FAULT_OR_HANDSHAKE",
    "INPUT_WAIT_NON_HARM",
])

REQUIRED_FIELDS = frozenset([
    "schema_version",
    "wal_seq",
    "prev_hash",
    "entry_hash",
    "boot_id",
    "pid",
    "mono_ns",
    "wall_utc_ns",
    "event_type",
    "gate_code",
    "cause_code",
    "req_id",
    "revocation_epoch",
    "hold_deadline_mono_ns",
    "cand2_seq",
    "cand2_entry_hash",
    "t13_dropped_total",
    "reset_authority_ref",
])


class WalError(Exception):
    """Base error for Governor mini-WAL operations."""


class WalIntegrityError(WalError):
    """Raised when WAL chain or framing integrity fails."""


def _no_floats(obj: Any) -> None:
    if isinstance(obj, float):
        raise ValueError("floats are forbidden in canonical WAL records")
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not isinstance(k, str):
                raise ValueError("JSON object keys must be strings")
            _no_floats(v)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            _no_floats(item)


def canonical_json_bytes(obj: Dict[str, Any]) -> bytes:
    """Encode a dict into canonical ASCII JSON bytes (sorted keys, no floats)."""
    _no_floats(obj)
    return json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")


def compute_entry_hash(entry_without_hash: Dict[str, Any]) -> str:
    """Compute SHA-256 hex digest over entry fields excluding entry_hash."""
    body = {k: v for k, v in entry_without_hash.items() if k != "entry_hash"}
    return hashlib.sha256(canonical_json_bytes(body)).hexdigest()


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _is_hex64(v: Any) -> bool:
    if not isinstance(v, str) or len(v) != 64:
        return False
    for ch in v:
        if ch not in "0123456789abcdef":
            return False
    return True


def _fullfsync_fd(fd: int) -> None:
    """Flush fd durably using macOS F_FULLFSYNC (fallback to fsync if unsupported)."""
    try:
        fcntl.fcntl(fd, F_FULLFSYNC)
    except OSError as exc:
        if exc.errno in (errno.ENOTTY, errno.EINVAL, errno.ENOTSUP, errno.EOPNOTSUPP):
            os.fsync(fd)
        else:
            raise


def _flush_dir(dir_path: str) -> None:
    fd = os.open(dir_path, os.O_RDONLY)
    try:
        _fullfsync_fd(fd)
    finally:
        os.close(fd)


def _write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    written = 0
    while written < len(data):
        n = os.write(fd, view[written:])
        if n <= 0:
            raise OSError("short write on Governor mini-WAL")
        written += n


def validate_entry_schema(entry: Dict[str, Any], expected_seq: int, expected_prev: str) -> None:
    """Validate one WAL entry dict against Contract v0.2 Section 2."""
    if not isinstance(entry, dict):
        raise WalIntegrityError("WAL entry is not a JSON object")
    keys = set(entry.keys())
    if not REQUIRED_FIELDS.issubset(keys):
        missing = sorted(REQUIRED_FIELDS - keys)
        raise WalIntegrityError(f"WAL entry missing required fields: {missing}")
    if entry["schema_version"] != SCHEMA_VERSION:
        raise WalIntegrityError(f"unsupported schema_version: {entry['schema_version']!r}")
    if not _is_int(entry["wal_seq"]) or entry["wal_seq"] != expected_seq:
        raise WalIntegrityError(f"wal_seq mismatch: got {entry['wal_seq']!r}, expected {expected_seq}")
    if not _is_hex64(entry["prev_hash"]) or entry["prev_hash"] != expected_prev:
        raise WalIntegrityError("prev_hash mismatch")
    if not _is_hex64(entry["entry_hash"]):
        raise WalIntegrityError("entry_hash is not a 64-hex sha256")
    calc = compute_entry_hash(entry)
    if entry["entry_hash"] != calc:
        raise WalIntegrityError("entry_hash verification failed")
    if not isinstance(entry["boot_id"], str) or not entry["boot_id"]:
        raise WalIntegrityError("boot_id must be a non-empty string")
    if not _is_int(entry["pid"]) or entry["pid"] <= 0:
        raise WalIntegrityError("pid must be a positive integer")
    if not _is_int(entry["mono_ns"]) or entry["mono_ns"] < 0:
        raise WalIntegrityError("mono_ns must be a non-negative integer")
    if not _is_int(entry["wall_utc_ns"]) or entry["wall_utc_ns"] < 0:
        raise WalIntegrityError("wall_utc_ns must be a non-negative integer")
    if entry["event_type"] not in EVENT_TYPES:
        raise WalIntegrityError(f"unknown event_type: {entry['event_type']!r}")
    gate_code = entry["gate_code"]
    if gate_code == "PERMIT":
        raise WalIntegrityError("FORBIDDEN: gate_code PERMIT persisted in WAL")
    if gate_code not in PERSISTED_GATE_CODES:
        raise WalIntegrityError(f"invalid persisted gate_code: {gate_code!r}")
    if not _is_int(entry["revocation_epoch"]) or entry["revocation_epoch"] < 0:
        raise WalIntegrityError("revocation_epoch must be a non-negative integer")
    if not _is_int(entry["t13_dropped_total"]) or entry["t13_dropped_total"] < 0:
        raise WalIntegrityError("t13_dropped_total must be a non-negative integer")
    if entry["event_type"] == "HOLD_ENTER":
        dl = entry["hold_deadline_mono_ns"]
        if not _is_int(dl) or dl <= 0:
            raise WalIntegrityError("HOLD_ENTER requires positive integer hold_deadline_mono_ns")
    if entry["event_type"] == "HALT_RESET":
        ref = entry["reset_authority_ref"]
        if not isinstance(ref, str) or not ref.strip():
            raise WalIntegrityError("HALT_RESET requires non-empty reset_authority_ref")


@dataclass
class WalReplayResult:
    """Deterministic result of replaying the Governor mini-WAL on startup."""

    status: str  # "OK" | "HALT_CORRUPT" | "HALT_MISSING_PRIOR"
    entries: List[Dict[str, Any]] = field(default_factory=list)
    last_seq: int = 0
    last_hash: str = ZERO_HASH
    halted: bool = False
    halt_reason: Optional[str] = None
    expired_holds: List[Tuple[str, str, str]] = field(default_factory=list)
    tombstoned_req_ids: Set[str] = field(default_factory=set)
    revocation_epoch: int = 0
    t13_dropped_total: int = 0
    corrupt_line_number: Optional[int] = None


class GovernorMiniWAL:
    """Append-only durable Governor mini-WAL."""

    def __init__(self, path: str, boot_id: str, pid: Optional[int] = None) -> None:
        if not boot_id or not isinstance(boot_id, str):
            raise ValueError("boot_id must be a non-empty string")
        self.path = os.path.abspath(path)
        self.boot_id = boot_id
        self.pid = os.getpid() if pid is None else pid
        self.last_seq = 0
        self.last_hash = ZERO_HASH
        self._dir_synced = False

    def replay(self, expect_existing: bool = False) -> WalReplayResult:
        """Replay WAL from line 1. Never calls cand2; never auto-executes.

        Any corrupt, truncated, or chain-broken tail fails closed into HALT.
        Any open HOLD from a prior PID or boot_id is immediately expired:
          - RECORDER_FAULT_OR_HANDSHAKE -> HALT
          - INPUT_WAIT_NON_HARM -> REFUSE
        """
        result = WalReplayResult(status="OK")
        if not os.path.exists(self.path):
            if expect_existing:
                result.status = "HALT_MISSING_PRIOR"
                result.halted = True
                result.halt_reason = "WAL_MISSING_AFTER_PRIOR_STATE"
            self.last_seq = 0
            self.last_hash = ZERO_HASH
            return result

        try:
            with open(self.path, "rb") as fh:
                raw = fh.read()
        except OSError as exc:
            result.status = "HALT_CORRUPT"
            result.halted = True
            result.halt_reason = f"WAL_UNREADABLE:{exc.errno}"
            return result

        if len(raw) == 0:
            if expect_existing:
                result.status = "HALT_CORRUPT"
                result.halted = True
                result.halt_reason = "WAL_EMPTY_AFTER_PRIOR_STATE"
            self.last_seq = 0
            self.last_hash = ZERO_HASH
            return result

        # A truncated final line (missing trailing newline) must fail closed into HALT.
        if not raw.endswith(b"\n"):
            result.status = "HALT_CORRUPT"
            result.halted = True
            result.halt_reason = "WAL_TRUNCATED_TAIL"
            result.corrupt_line_number = raw.count(b"\n") + 1
            return result

        lines = raw.split(b"\n")[:-1]
        expected_seq = 1
        expected_prev = ZERO_HASH
        open_holds: Dict[str, Tuple[str, str, int]] = {}  # req_id -> (cause_code, boot_id, pid)

        for idx, line_bytes in enumerate(lines, start=1):
            try:
                text = line_bytes.decode("ascii")
                entry = json.loads(text)
                validate_entry_schema(entry, expected_seq, expected_prev)
            except Exception as exc:
                result.status = "HALT_CORRUPT"
                result.halted = True
                result.halt_reason = f"WAL_CORRUPT_LINE_{idx}:{exc}"
                result.corrupt_line_number = idx
                self.last_seq = result.last_seq
                self.last_hash = result.last_hash
                return result

            result.entries.append(entry)
            result.last_seq = entry["wal_seq"]
            result.last_hash = entry["entry_hash"]
            expected_seq += 1
            expected_prev = entry["entry_hash"]

            if entry["revocation_epoch"] > result.revocation_epoch:
                result.revocation_epoch = entry["revocation_epoch"]
            if entry["t13_dropped_total"] > result.t13_dropped_total:
                result.t13_dropped_total = entry["t13_dropped_total"]

            ev = entry["event_type"]
            req_id = entry["req_id"]

            if ev == "HOLD_ENTER" and isinstance(req_id, str):
                open_holds[req_id] = (str(entry["cause_code"] or ""), entry["boot_id"], entry["pid"])
            elif ev == "HOLD_EXPIRE" and isinstance(req_id, str):
                open_holds.pop(req_id, None)
                result.tombstoned_req_ids.add(req_id)
            elif ev in ("HUMAN_WITHDRAWN", "REFUSE_ISSUED", "LATE_CONFIRMED_IGNORED"):
                if isinstance(req_id, str):
                    open_holds.pop(req_id, None)
                    result.tombstoned_req_ids.add(req_id)
            elif ev == "HALT_LATCH":
                result.halted = True
                result.halt_reason = str(entry["cause_code"] or "HALT_LATCH")
                if isinstance(req_id, str):
                    open_holds.pop(req_id, None)
            elif ev == "HALT_RESET":
                result.halted = False
                result.halt_reason = None

        # Expire any open HOLD from a prior PID or boot_id immediately.
        for req_id, (cause_code, entry_boot, entry_pid) in sorted(open_holds.items()):
            if entry_boot != self.boot_id or entry_pid != self.pid:
                if cause_code == "RECORDER_FAULT_OR_HANDSHAKE":
                    target = "HALT"
                    result.halted = True
                    result.halt_reason = "PRIOR_HOLD_RECORDER_FAULT_EXPIRED"
                else:
                    target = "REFUSE"
                result.expired_holds.append((req_id, cause_code, target))
                result.tombstoned_req_ids.add(req_id)

        self.last_seq = result.last_seq
        self.last_hash = result.last_hash
        return result

    def append(
        self,
        *,
        event_type: str,
        gate_code: str,
        cause_code: Optional[str],
        req_id: Optional[str],
        revocation_epoch: int,
        t13_dropped_total: int,
        hold_deadline_mono_ns: Optional[int] = None,
        cand2_seq: Optional[int] = None,
        cand2_entry_hash: Optional[str] = None,
        reset_authority_ref: Optional[str] = None,
        mono_ns: Optional[int] = None,
        wall_utc_ns: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Durably append one canonical JSONL line and F_FULLFSYNC."""
        if gate_code == "PERMIT":
            raise ValueError("PERMIT must never be persisted in the Governor mini-WAL")
        if gate_code not in PERSISTED_GATE_CODES:
            raise ValueError(f"invalid persisted gate_code: {gate_code!r}")
        if event_type not in EVENT_TYPES:
            raise ValueError(f"invalid event_type: {event_type!r}")
        if event_type == "HOLD_ENTER":
            if not _is_int(hold_deadline_mono_ns) or hold_deadline_mono_ns <= 0:
                raise ValueError("HOLD_ENTER requires positive integer hold_deadline_mono_ns")
        if event_type == "HALT_RESET":
            if not isinstance(reset_authority_ref, str) or not reset_authority_ref.strip():
                raise ValueError("HALT_RESET requires non-empty reset_authority_ref")
        if not _is_int(revocation_epoch) or revocation_epoch < 0:
            raise ValueError("revocation_epoch must be a non-negative integer")
        if not _is_int(t13_dropped_total) or t13_dropped_total < 0:
            raise ValueError("t13_dropped_total must be a non-negative integer")

        next_seq = self.last_seq + 1
        entry: Dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "wal_seq": next_seq,
            "prev_hash": self.last_hash,
            "boot_id": self.boot_id,
            "pid": self.pid,
            "mono_ns": time.monotonic_ns() if mono_ns is None else mono_ns,
            "wall_utc_ns": time.time_ns() if wall_utc_ns is None else wall_utc_ns,
            "event_type": event_type,
            "gate_code": gate_code,
            "cause_code": cause_code,
            "req_id": req_id,
            "revocation_epoch": revocation_epoch,
            "hold_deadline_mono_ns": hold_deadline_mono_ns,
            "cand2_seq": cand2_seq,
            "cand2_entry_hash": cand2_entry_hash,
            "t13_dropped_total": t13_dropped_total,
            "reset_authority_ref": reset_authority_ref,
        }
        entry["entry_hash"] = compute_entry_hash(entry)
        validate_entry_schema(entry, next_seq, self.last_hash)

        line = canonical_json_bytes(entry) + b"\n"
        parent = os.path.dirname(self.path)
        if parent and not os.path.exists(parent):
            os.makedirs(parent, mode=0o700, exist_ok=True)

        existed = os.path.exists(self.path)
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            _write_all(fd, line)
            _fullfsync_fd(fd)
        finally:
            os.close(fd)

        if not existed or not self._dir_synced:
            if parent:
                _flush_dir(parent)
            self._dir_synced = True

        self.last_seq = next_seq
        self.last_hash = entry["entry_hash"]
        return entry
