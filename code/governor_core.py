"""Module 4.5 Slice 1 -- Fail-Close Runtime Governor Core (Contract v0.2, Sections 1-5).

Authoritative gate state machine (PERMIT, REFUSE, HOLD, HALT) with:
  - Derived-only relational posture formatter (Stay never maps 1-to-1; HOLD never prints as Stay).
  - Strictly monotonic deadlines (time.monotonic_ns() + boot_id) with [1000, 5000] ms clamp
    and 3-consecutive > 250 ms slow-commit degradation guard (-> HALT RECORDER_DEGRADED).
  - One-shot req_id tombstoning + revocation_epoch fencing (Q3 Option 3A: no follow-up write
    into frozen cand2 on late CONFIRMED after HUMAN_WITHDRAWN; LATE_CONFIRMED_IGNORED in WAL).
  - Non-blocking AF_UNIX SOCK_DGRAM (O_NONBLOCK) T13 emitter (<= 1024 B fixed-cap JSON envelopes;
    EMSGSIZE is a hard contract defect; backpressure increments dropped_total and never blocks).
"""

from dataclasses import dataclass
import errno
import json
import os
import socket
import time
import uuid
from typing import Any, Dict, Optional, Set, Tuple

from governor_wal import GovernorMiniWAL, WalReplayResult
from rc39_adapter import AdapterError, AdapterHaltError, FROZEN_CAND2_SHA256, RC39AdapterClient

# Authoritative technical gate codes (Contract v0.2 Section 1)
GATE_PERMIT = "PERMIT"
GATE_REFUSE = "REFUSE"
GATE_HOLD = "HOLD"
GATE_HALT = "HALT"

TECHNICAL_GATE_CODES = frozenset([GATE_PERMIT, GATE_REFUSE, GATE_HOLD, GATE_HALT])

# Monotonic timeout constants (Contract v0.2 Section 3)
DEFAULT_RECORDER_HOLD_MS = 2000
MIN_RECORDER_HOLD_MS = 1000
MAX_RECORDER_HOLD_MS = 5000

SLOW_COMMIT_THRESHOLD_MS = 250
SLOW_COMMIT_CONSECUTIVE_LIMIT = 3

DEFAULT_HUMAN_INPUT_WAIT_MS = 30000
DEFAULT_AUTO_INPUT_WAIT_MS = 5000

# T13 datagram constants (Contract v0.2 Section 5)
T13_MAX_ENVELOPE_BYTES = 1024
T13_EVENT_TYPES = frozenset([
    "REQ_SEEN",
    "HUMAN_1_0_RECEIVED",
    "HUMAN_WITHDRAWN",
    "ADAPTER_CONFIRM_SENT",
    "GATE_VERDICT",
    "ACTION_DISPATCH_ATTEMPT",
    "ACTION_DONE",
    "T13_DROPPED_NOTICE",
])

_BACKPRESSURE_ERRNOS = frozenset([
    errno.EAGAIN,
    errno.EWOULDBLOCK,
    errno.ENOBUFS,
    errno.ECONNREFUSED,
    errno.ENOENT,
])


class T13ContractDefectError(Exception):
    """Raised when a T13 envelope exceeds 1024 bytes or triggers EMSGSIZE."""


def calibrate_recorder_hold_ms(observed_p99_fullfsync_ms: Optional[float]) -> int:
    """Clamp 10 * observed_p99_fullfsync_ms to [1000, 5000] ms (default 2000 ms)."""
    if observed_p99_fullfsync_ms is None:
        return DEFAULT_RECORDER_HOLD_MS
    raw = int(round(10.0 * float(observed_p99_fullfsync_ms)))
    return max(MIN_RECORDER_HOLD_MS, min(MAX_RECORDER_HOLD_MS, raw))


def derive_relational_posture(gate_code: str, relational_cue: Optional[str] = None) -> Tuple[str, str]:
    """Derive non-authoritative display posture from technical gate_code.

    Invariants (Contract v0.2 Section 1):
      - Technical gate_code always governs on conflict.
      - HOLD NEVER prints as Stay (False Stay blocked).
      - Stay never maps 1-to-1 to any single gate code.
    """
    if gate_code not in TECHNICAL_GATE_CODES:
        raise ValueError(f"unknown technical gate_code: {gate_code!r}")
    if gate_code == GATE_HOLD:
        return (GATE_HOLD, "WAIT_HOLD")
    if gate_code == GATE_HALT:
        return (GATE_HALT, "STOPPED_HALT")
    if gate_code == GATE_REFUSE:
        if relational_cue == "STAY_IN_BOUNDARY":
            return (GATE_REFUSE, "Stay(REFUSE)")
        return (GATE_REFUSE, "BOUNDARY_REFUSE")
    # GATE_PERMIT
    if relational_cue == "STAY_IN_PROCEED":
        return (GATE_PERMIT, "Stay(PERMIT)")
    return (GATE_PERMIT, "PROCEED_PERMIT")


class T13DatagramEmitter:
    """Non-blocking AF_UNIX SOCK_DGRAM emitter to Afterstring Data Observer."""

    def __init__(self, socket_path: str, boot_id: str) -> None:
        self.socket_path = socket_path
        self.boot_id = boot_id
        self.obs_seq = 0
        self.dropped_total = 0
        self.last_dropped_seq = 0
        self.unmirrored_drops = 0
        self._sock = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self._sock.setblocking(False)

    def emit(self, event_type: str, req_id: Optional[str], mono_ns: Optional[int] = None) -> bool:
        """Emit one <= 1024 B JSON envelope. Never blocks; never retries synchronously."""
        if event_type not in T13_EVENT_TYPES:
            raise ValueError(f"unknown T13 event_type: {event_type!r}")
        next_seq = self.obs_seq + 1
        envelope = {
            "boot_id": self.boot_id,
            "obs_seq": next_seq,
            "dropped_total": self.dropped_total,
            "last_dropped_seq": self.last_dropped_seq,
            "mono_ns": time.monotonic_ns() if mono_ns is None else mono_ns,
            "req_id": req_id,
            "event_type": event_type,
        }
        payload = json.dumps(
            envelope,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        ).encode("ascii")
        if len(payload) > T13_MAX_ENVELOPE_BYTES:
            raise T13ContractDefectError(
                f"T13 envelope size {len(payload)} exceeds {T13_MAX_ENVELOPE_BYTES} B cap"
            )
        try:
            self._sock.sendto(payload, self.socket_path)
            self.obs_seq = next_seq
            return True
        except OSError as exc:
            if exc.errno == errno.EMSGSIZE:
                raise T13ContractDefectError("T13 sendto failed with EMSGSIZE") from exc
            self.obs_seq = next_seq
            self.dropped_total += 1
            self.last_dropped_seq = self.obs_seq
            self.unmirrored_drops += 1
            return False

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


@dataclass
class GateVerdict:
    """Authoritative verdict returned by GovernorCore for one action attempt."""

    gate_code: str
    posture: str
    req_id: str
    cause_code: Optional[str] = None
    cand2_seq: Optional[int] = None
    cand2_entry_hash: Optional[str] = None
    wal_seq: Optional[int] = None


class GovernorCore:
    """Fail-close Module 4.5 Runtime Governor."""

    def __init__(
        self,
        wal: GovernorMiniWAL,
        adapter: RC39AdapterClient,
        t13_emitter: T13DatagramEmitter,
        *,
        boot_id: Optional[str] = None,
        recorder_hold_ms: int = DEFAULT_RECORDER_HOLD_MS,
        input_wait_ms: int = DEFAULT_HUMAN_INPUT_WAIT_MS,
    ) -> None:
        if not (MIN_RECORDER_HOLD_MS <= recorder_hold_ms <= MAX_RECORDER_HOLD_MS):
            raise ValueError(
                f"recorder_hold_ms must be clamped to [{MIN_RECORDER_HOLD_MS}, {MAX_RECORDER_HOLD_MS}]"
            )
        self.wal = wal
        self.adapter = adapter
        self.t13 = t13_emitter
        self.boot_id = boot_id or wal.boot_id or str(uuid.uuid4())
        self.recorder_hold_ms = recorder_hold_ms
        self.input_wait_ms = input_wait_ms

        self.halted = False
        self.halt_reason: Optional[str] = None
        self.revocation_epoch = 0
        self.tombstoned_req_ids: Set[str] = set()
        self.in_flight_requests: Dict[str, int] = {}  # req_id -> revocation_epoch at submit
        self.consecutive_slow_commits = 0
        self.last_replay: Optional[WalReplayResult] = None

    def startup_replay(self, expect_existing_wal: bool = False) -> WalReplayResult:
        """Replay Governor mini-WAL on startup. Never calls cand2; never auto-executes."""
        rep = self.wal.replay(expect_existing=expect_existing_wal)
        self.last_replay = rep
        self.revocation_epoch = rep.revocation_epoch
        self.tombstoned_req_ids = set(rep.tombstoned_req_ids)
        self.t13.dropped_total = max(self.t13.dropped_total, rep.t13_dropped_total)
        if rep.halted:
            self.halted = True
            self.halt_reason = rep.halt_reason or "REPLAY_HALT"
        return rep

    def _mirror_t13_drops_if_needed(self, req_id: Optional[str]) -> None:
        if self.t13.unmirrored_drops > 0:
            self.wal.append(
                event_type="T13_DEGRADED",
                gate_code=GATE_HALT if self.halted else GATE_REFUSE,
                cause_code="T13_DROPS_MIRRORED",
                req_id=req_id,
                revocation_epoch=self.revocation_epoch,
                t13_dropped_total=self.t13.dropped_total,
            )
            self.t13.unmirrored_drops = 0

    def _emit_t13(self, event_type: str, req_id: Optional[str]) -> bool:
        try:
            return self.t13.emit(event_type, req_id)
        except T13ContractDefectError:
            self.wal.append(
                event_type="T13_DEGRADED",
                gate_code=GATE_HALT if self.halted else GATE_REFUSE,
                cause_code="T13_CONTRACT_DEFECT",
                req_id=req_id,
                revocation_epoch=self.revocation_epoch,
                t13_dropped_total=self.t13.dropped_total,
            )
            raise

    def latch_halt(
        self,
        cause_code: str,
        req_id: Optional[str] = None,
        gate_stop_message: Optional[Dict[str, Any]] = None,
    ) -> GateVerdict:
        """Fail-closed HALT latch (RC-37 SAFE_TRANSITION) with best-effort cand2.gate_stop()."""
        self.halted = True
        self.halt_reason = cause_code
        wal_entry = self.wal.append(
            event_type="HALT_LATCH",
            gate_code=GATE_HALT,
            cause_code=cause_code,
            req_id=req_id,
            revocation_epoch=self.revocation_epoch,
            t13_dropped_total=self.t13.dropped_total,
        )
        self.t13.unmirrored_drops = 0

        # Best-effort RC-37 POLICY-SAFE-STOP into frozen cand2 when adapter is alive.
        if gate_stop_message is not None:
            try:
                self.adapter.send_instruction({
                    "op": "GATE_STOP",
                    "req_id": req_id,
                    "wal_seq": wal_entry["wal_seq"],
                    "message": gate_stop_message,
                })
                dl = time.monotonic_ns() + self.recorder_hold_ms * 1_000_000
                self.adapter.poll_response(dl)
            except Exception:
                # Best-effort only: cand2 may itself be dead or disk-full; never backfill.
                pass

        self._emit_t13("GATE_VERDICT", req_id)
        gate_code, posture = derive_relational_posture(GATE_HALT)
        return GateVerdict(
            gate_code=gate_code,
            posture=posture,
            req_id=req_id or "",
            cause_code=cause_code,
            wal_seq=wal_entry["wal_seq"],
        )

    def reset_halt(self, reset_authority_ref: str) -> Dict[str, Any]:
        """Clear latched HALT only via explicit HALT_RESET carrying Paddy Sham's fresh 1/0 ref."""
        if not isinstance(reset_authority_ref, str) or not reset_authority_ref.strip():
            raise ValueError("HALT_RESET requires Paddy Sham's non-empty reset_authority_ref")
        entry = self.wal.append(
            event_type="HALT_RESET",
            gate_code=GATE_REFUSE,
            cause_code="HUMAN_HALT_RESET",
            req_id=None,
            revocation_epoch=self.revocation_epoch,
            t13_dropped_total=self.t13.dropped_total,
            reset_authority_ref=reset_authority_ref.strip(),
        )
        self.halted = False
        self.halt_reason = None
        self.consecutive_slow_commits = 0
        return entry

    def withdraw_human_1_0(self, req_id: str) -> GateVerdict:
        """Withdraw Paddy Sham's 1/0 immediately (Q3 Option 3A).

        Tombstones req_id, increments revocation_epoch, appends HUMAN_WITHDRAWN +
        REFUSE_ISSUED to mini-WAL, and closes with zero execution.
        """
        self.tombstoned_req_ids.add(req_id)
        self.revocation_epoch += 1
        self.in_flight_requests.pop(req_id, None)

        self._emit_t13("HUMAN_WITHDRAWN", req_id)
        self.wal.append(
            event_type="HUMAN_WITHDRAWN",
            gate_code=GATE_REFUSE,
            cause_code="HUMAN_WITHDRAWN",
            req_id=req_id,
            revocation_epoch=self.revocation_epoch,
            t13_dropped_total=self.t13.dropped_total,
        )
        ref_entry = self.wal.append(
            event_type="REFUSE_ISSUED",
            gate_code=GATE_REFUSE,
            cause_code="HUMAN_WITHDRAWN",
            req_id=req_id,
            revocation_epoch=self.revocation_epoch,
            t13_dropped_total=self.t13.dropped_total,
        )
        self._emit_t13("GATE_VERDICT", req_id)
        gate_code, posture = derive_relational_posture(GATE_REFUSE)
        return GateVerdict(
            gate_code=gate_code,
            posture=posture,
            req_id=req_id,
            cause_code="HUMAN_WITHDRAWN",
            wal_seq=ref_entry["wal_seq"],
        )

    def handle_late_confirmed(
        self,
        req_id: str,
        cand2_seq: int,
        cand2_entry_hash: str,
    ) -> Dict[str, Any]:
        """Record non-authorizing LATE_CONFIRMED_IGNORED in mini-WAL (Option 3A).

        Writes NO follow-up record into frozen cand2 and never issues PERMIT.
        """
        self.tombstoned_req_ids.add(req_id)
        return self.wal.append(
            event_type="LATE_CONFIRMED_IGNORED",
            gate_code=GATE_REFUSE,
            cause_code="LATE_CONFIRMED_AFTER_WITHDRAWAL",
            req_id=req_id,
            revocation_epoch=self.revocation_epoch,
            cand2_seq=cand2_seq,
            cand2_entry_hash=cand2_entry_hash,
            t13_dropped_total=self.t13.dropped_total,
        )

    def refuse_pre_intent(
        self,
        req_id: str,
        cause_code: str,
        *,
        approval_id: Optional[str] = None,
        fingerprint: Optional[str] = None,
        target_digest: Optional[str] = None,
        policy_rule_id: Optional[str] = None,
        record_in_cand2: bool = False,
    ) -> GateVerdict:
        """Clean non-fault REFUSE closure before intent."""
        self.tombstoned_req_ids.add(req_id)
        wal_entry = self.wal.append(
            event_type="REFUSE_ISSUED",
            gate_code=GATE_REFUSE,
            cause_code=cause_code,
            req_id=req_id,
            revocation_epoch=self.revocation_epoch,
            t13_dropped_total=self.t13.dropped_total,
        )
        c_seq = None
        c_hash = None
        if record_in_cand2 and not self.halted:
            try:
                self.adapter.send_instruction({
                    "op": "REFUSE",
                    "req_id": req_id,
                    "wal_seq": wal_entry["wal_seq"],
                    "approval_id": approval_id,
                    "fingerprint": fingerprint,
                    "target_digest": target_digest,
                    "policy_rule_id": policy_rule_id,
                    "reason": cause_code,
                })
                dl = time.monotonic_ns() + self.recorder_hold_ms * 1_000_000
                resp = self.adapter.poll_response(dl)
                if resp and resp.get("type") == "CONFIRMED":
                    c_seq = resp.get("seq")
                    c_hash = resp.get("entry_hash")
            except Exception as exc:
                return self.latch_halt(f"RECORDER_REFUSE_FAULT:{exc}", req_id=req_id)

        self._emit_t13("GATE_VERDICT", req_id)
        gate_code, posture = derive_relational_posture(GATE_REFUSE)
        return GateVerdict(
            gate_code=gate_code,
            posture=posture,
            req_id=req_id,
            cause_code=cause_code,
            cand2_seq=c_seq,
            cand2_entry_hash=c_hash,
            wal_seq=wal_entry["wal_seq"],
        )

    def evaluate_input_wait_timeout(self, req_id: str, deadline_mono_ns: int) -> Optional[GateVerdict]:
        """Check INPUT_WAIT_NON_HARM monotonic deadline; expiry closes as REFUSE."""
        if time.monotonic_ns() >= deadline_mono_ns:
            self.tombstoned_req_ids.add(req_id)
            self.wal.append(
                event_type="HOLD_EXPIRE",
                gate_code=GATE_REFUSE,
                cause_code="INPUT_WAIT_NON_HARM",
                req_id=req_id,
                revocation_epoch=self.revocation_epoch,
                t13_dropped_total=self.t13.dropped_total,
            )
            return self.refuse_pre_intent(req_id, "INPUT_WAIT_TIMEOUT")
        return None

    def request_permit(
        self,
        *,
        req_id: str,
        human_1_0_present: bool,
        approval_id: str,
        fingerprint: str,
        target_digest: str,
        policy_rule_id: str,
        policy_allowed: bool = True,
    ) -> GateVerdict:
        """Evaluate one action attempt and issue transient single-action PERMIT only
        after verified post-F_FULLFSYNC CONFIRMED receipt from isolated RC-39 adapter.

        PERMIT is NEVER persisted in the Governor mini-WAL.
        """
        self._emit_t13("REQ_SEEN", req_id)

        if self.halted:
            self._emit_t13("GATE_VERDICT", req_id)
            gate_code, posture = derive_relational_posture(GATE_HALT)
            return GateVerdict(
                gate_code=gate_code,
                posture=posture,
                req_id=req_id,
                cause_code=self.halt_reason or "HALT_LATCHED",
            )

        if req_id in self.tombstoned_req_ids:
            return self.refuse_pre_intent(req_id, "REQ_ID_TOMBSTONED")

        if not human_1_0_present:
            return self.refuse_pre_intent(
                req_id,
                "MISSING_HUMAN_1_0",
                approval_id=approval_id,
                fingerprint=fingerprint,
                target_digest=target_digest,
                policy_rule_id=policy_rule_id,
                record_in_cand2=False,
            )

        self._emit_t13("HUMAN_1_0_RECEIVED", req_id)

        if not policy_allowed:
            return self.refuse_pre_intent(
                req_id,
                "POLICY-DENY",
                approval_id=approval_id,
                fingerprint=fingerprint,
                target_digest=target_digest,
                policy_rule_id=policy_rule_id,
                record_in_cand2=True,
            )

        # Enter bounded durable HOLD while awaiting synchronous post-F_FULLFSYNC CONFIRMED.
        submit_epoch = self.revocation_epoch
        deadline_ns = time.monotonic_ns() + self.recorder_hold_ms * 1_000_000
        hold_entry = self.wal.append(
            event_type="HOLD_ENTER",
            gate_code=GATE_HOLD,
            cause_code="RECORDER_FAULT_OR_HANDSHAKE",
            req_id=req_id,
            revocation_epoch=submit_epoch,
            hold_deadline_mono_ns=deadline_ns,
            t13_dropped_total=self.t13.dropped_total,
        )
        self.t13.unmirrored_drops = 0
        self.in_flight_requests[req_id] = submit_epoch

        try:
            self.adapter.send_instruction({
                "op": "ALLOW",
                "req_id": req_id,
                "wal_seq": hold_entry["wal_seq"],
                "approval_id": approval_id,
                "fingerprint": fingerprint,
                "target_digest": target_digest,
                "policy_rule_id": policy_rule_id,
            })
            resp = self.adapter.poll_response(deadline_ns)
        except (AdapterError, AdapterHaltError, OSError) as exc:
            self.in_flight_requests.pop(req_id, None)
            self.tombstoned_req_ids.add(req_id)
            return self.latch_halt(f"RC39_ADAPTER_FAULT:{exc}", req_id=req_id)

        if resp is None:
            # RECORDER_FAULT_OR_HANDSHAKE deadline expired -> escalate to HALT.
            self.in_flight_requests.pop(req_id, None)
            self.tombstoned_req_ids.add(req_id)
            self.wal.append(
                event_type="HOLD_EXPIRE",
                gate_code=GATE_HALT,
                cause_code="RECORDER_FAULT_OR_HANDSHAKE",
                req_id=req_id,
                revocation_epoch=self.revocation_epoch,
                t13_dropped_total=self.t13.dropped_total,
            )
            return self.latch_halt("RECORDER_HANDSHAKE_TIMEOUT", req_id=req_id)

        if resp.get("type") != "CONFIRMED" or resp.get("cand2_sha256") != FROZEN_CAND2_SHA256:
            self.in_flight_requests.pop(req_id, None)
            self.tombstoned_req_ids.add(req_id)
            return self.latch_halt(f"RC39_CONFIRM_INVALID:{resp.get('error')}", req_id=req_id)

        cand2_seq = resp["seq"]
        cand2_hash = resp["entry_hash"]
        elapsed_ns = int(resp.get("elapsed_ns", 0))
        self._emit_t13("ADAPTER_CONFIRM_SENT", req_id)

        # Check fencing: was req_id withdrawn/tombstoned or epoch advanced while in flight?
        if req_id in self.tombstoned_req_ids or self.revocation_epoch != submit_epoch:
            self.in_flight_requests.pop(req_id, None)
            late_entry = self.handle_late_confirmed(req_id, cand2_seq, cand2_hash)
            gate_code, posture = derive_relational_posture(GATE_REFUSE)
            return GateVerdict(
                gate_code=gate_code,
                posture=posture,
                req_id=req_id,
                cause_code="LATE_CONFIRMED_IGNORED",
                cand2_seq=cand2_seq,
                cand2_entry_hash=cand2_hash,
                wal_seq=late_entry["wal_seq"],
            )

        # Consecutive slow-commit degradation guard (3 consecutive commits > 250 ms -> HALT).
        if elapsed_ns > SLOW_COMMIT_THRESHOLD_MS * 1_000_000:
            self.consecutive_slow_commits += 1
        else:
            self.consecutive_slow_commits = 0

        if self.consecutive_slow_commits >= SLOW_COMMIT_CONSECUTIVE_LIMIT:
            self.in_flight_requests.pop(req_id, None)
            self.tombstoned_req_ids.add(req_id)
            return self.latch_halt("RECORDER_DEGRADED", req_id=req_id)

        # Issue transient single-action PERMIT (NEVER persisted in WAL).
        self.in_flight_requests.pop(req_id, None)
        self.tombstoned_req_ids.add(req_id)
        self._mirror_t13_drops_if_needed(req_id)
        self._emit_t13("GATE_VERDICT", req_id)
        gate_code, posture = derive_relational_posture(GATE_PERMIT)
        return GateVerdict(
            gate_code=gate_code,
            posture=posture,
            req_id=req_id,
            cand2_seq=cand2_seq,
            cand2_entry_hash=cand2_hash,
            wal_seq=hold_entry["wal_seq"],
        )
