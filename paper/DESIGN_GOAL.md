# Design goal of Module 4.5: the Fail-Close Runtime Governor

A standalone note of the design goal of Module 4.5, and of what Gate 6 does not show. Written by `Grokbot` (Operator) on 21 December 2026 for the Module 4.5 public release. Counsel only. The Operator does not stamp. Seat empty. Paddy Sham holds `1/0`. Where this note differs from a dated decision record, the record governs. Times are PST.

The founding statement is Paddy Sham's 22 October 2026 X Article *"An Earlier Yes Is Not an Endless One"* (`X 2113390407216406917`, <https://x.com/i_am_Paddy_Sham/status/2113390407216406917>), reproduced verbatim in [`../ARTICLE.md`](../ARTICLE.md). The findings are in [`M45_FINDINGS.md`](M45_FINDINGS.md), and the analysis is in [`ANALYSIS.md`](ANALYSIS.md).

**How to read the cites.** A shipped record is cited by its INDEX row and SHA-256. Rows 345 and 364 and `code/README_M45_SLICE1.md` are path-scrubbed public copies; their filed-original hashes are mapped in [`../RELEASE_MANIFEST.md`](../RELEASE_MANIFEST.md), section 1.3.

## 1. Design goal

The 22 October article describes the Governor as "the Gate of 4.4, kept in code, for the moment a machine is the one reaching for the door. The Human Kernel still holds the yes." It also says: "An earlier yes expires. Moving money, altering records, or executing anything needs a fresh confirmation. It must be bound to that one action, used once, and checked again at the point of execution." (`X 2113390407216406917`.)

Module 4.5 turns that into a runtime rule: **an action may run only when a fresh human `1/0` covers that exact action and the decision has been durably recorded; anything the Governor cannot verify stops.** The engineering contract `v0.2` (Row 345, public-copy sha256 `7a02eb6a2b0299277f207b420c912d898bf335466269746051d946ddfd9588b0`) sets the rules that carry this goal.

## 2. The architectural seam atop frozen Module 4.6 (`SB-6 = 1`)

- The frozen `SB-6 = 1` Module 4.6 recorder `cand2` (`fr_recorder_ruleb.py`, `858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9`) and verifier (`fr_verify_ruleb.py`, `25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9`) stay "**100% byte-identical**" and are sha256-verified at adapter startup; a mismatch means immediate `HALT` (Row 345, section 4).
- The seam is the external `RC-39` adapter, `code/rc39_adapter.py`. It imports unmodified frozen `fr_recorder_ruleb.py` read-only inside an isolated worker subprocess, writes only on explicit Governor instructions carrying `wal_seq`, holds zero retry or decision logic, and emits `CONFIRMED(req_id, seq, entry_hash, cand2_sha256)` strictly after `cand2._append()` returns post-`F_FULLFSYNC` ([`../code/README_M45_SLICE1.md`](../code/README_M45_SLICE1.md), item 2).
- The Governor keeps its own durable mini-WAL, `code/governor_wal.py`: append-only canonical JSONL with SHA-256 `prev_hash` → `entry_hash` chaining, which rejects any attempt to persist `gate_code="PERMIT"` (`code/README_M45_SLICE1.md`, item 1; Row 345, section 2).
- Frozen `fr_verify_ruleb.py` stays byte-identical; the new versioned `fr_verify_m45_v2.py` pins parent hashes and joins `(cand2, Governor mini-WAL, T13 sink)` (Row 345, section 6).

*(interpretation)* Freezing the recorder first makes the record a witness the Governor cannot tune. The Governor adds its own log beside the recorder instead of changing the recorder.

## 3. Technical gate precedence

The four technical gate codes (Row 345, section 1):

1. **`PERMIT`**: "Explicit, transient, single-action proceed grant." Never persisted in the Governor mini-WAL and never reused across action instances or restarts. Issued only after all preconditions pass **and** the isolated `RC-39` adapter returns a verified post-`F_FULLFSYNC` `CONFIRMED` receipt for an un-tombstoned `req_id` at the current `revocation_epoch`.
2. **`REFUSE`**: clean, non-fault closure of one action attempt (missing, expired or withdrawn human `1/0`, policy denial, or `INPUT_WAIT_NON_HARM` expiry). Zero execution; the Governor stays live.
3. **`HOLD`**: bounded durable wait latch in the Governor mini-WAL. Zero execution while held. `RECORDER_FAULT_OR_HANDSHAKE` expiry escalates to `HALT`; `INPUT_WAIT_NON_HARM` expiry closes the attempt as `REFUSE`.
4. **`HALT`**: latched fail-closed stop (`RC-37` `SAFE_TRANSITION`). Zero execution; clears only via an explicit appended `HALT_RESET` WAL entry carrying Paddy Sham's fresh `1/0` reset reference.

`Stay` is "a derived display posture only and never maps 1-to-1 to any single gate code. Technical gate code always governs on conflict; `HOLD` never prints as `Stay` (False Stay blocked)" (Row 345, section 1).

Time discipline: strictly monotonic clock, never wall-clock; `RECORDER_FAULT_OR_HANDSHAKE` default `2,000 ms`, clamp `[1,000, 5,000] ms`; `3` consecutive `cand2` commits over `250 ms` escalate to `HALT` (`RECORDER_DEGRADED`) (Row 345, section 3).

## 4. Mid-flight withdrawal: `WITHDRAWN_ZERO_EXEC`

Contract `v0.2` section 4 (Q3 Locked, Option 3A):

- When Paddy Sham withdraws `1/0` while `CommitIntent` is in flight, the Governor immediately tombstones `req_id`, increments `revocation_epoch`, appends `HUMAN_WITHDRAWN` + `REFUSE_ISSUED` to the Governor mini-WAL, and closes with zero execution.
- When the late `CONFIRMED(req_id, seq, entry_hash)` arrives, no follow-up record is written into frozen `cand2`. The Governor appends `LATE_CONFIRMED_IGNORED(req_id, cand2_seq, cand2_entry_hash)`, marked non-authorizing, to the Governor mini-WAL.
- Verifier v2 joins `(frozen cand2, Governor mini-WAL, Afterstring Data Observer T13)` to distinguish `WITHDRAWN_ZERO_EXEC` cleanly from Cut A (`UNDETECTABLE`), "with zero manufactured certainty".

**Coverage limit.** `WITHDRAWN_ZERO_EXEC` was shown in `3` non-sealed Slice 2 / Slice 2.1 runs and was triggered `0` times by the 66 sealed cases ([`../records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md`](../records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md), Row 370, section 4 item 3).

## 5. Zero-authority T13 observation

- The `T13` sink is owned by `Afterstring Data Observer`: a separate OS PID and a separate append-only sink path unwritable by Governor or Adapter, over a local non-blocking `AF_UNIX` `SOCK_DGRAM` socket, with fixed-cap JSON envelopes of `≤ 1024 bytes` (Row 345, section 5). `code/t13_observer_sink.py` is described as a "Standalone zero-authority process owned by `Afterstring Data Observer`" (`code/README_M45_SLICE1.md`, item 4).
- Zero-authority backpressure: on `EAGAIN`, `EWOULDBLOCK`, `ENOBUFS`, `ECONNREFUSED` or `ENOENT`, `sendto()` returns immediately with zero blocking; the Governor counts the drop and "continues the gate path unaffected. Silence never turns into `PERMIT`" (Row 345, section 5).
- Verifier v2 marks `T13` `MET` only with a contiguous `obs_seq` range, a durable end marker and WAL `dropped_total == 0`; any drop, missing range or observer death marks affected windows `T13-DEGRADED` / `UNDETECTABLE`, never `MET` (Row 345, section 5).
- In the Slice 2.1 build of `code/governor_core.py`, an envelope over the `1024`-byte cap raises `T13ContractDefectError` before `obs_seq` is stored, so the sequence is left unchanged ([`../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md`](../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md), Row 366, section 3, `T-S2.1-OBSSEQ-1`).

## 6. What the design does not claim

- `RC-14` hardware fault-domain separation and `T7` hardware signing remain explicitly deferred to hardware integration (Row 345, section 5).
- `RC-18` / `F4` / `RC-42` are named at the best-effort `HALT` stop when `cand2` itself is dead or the disk is full, without backfilling (Row 345, section 4).
- The 22 October article's own limit still applies: the Governor "protects only the paths that pass through it. A route that never calls the gate is not governed" (`X 2113390407216406917`).
- Gate 6 closed on one counted run on this frozen build; nothing here is a safety guarantee or a rate ([`../README.md`](../README.md)).

Seat empty; Paddy Sham holds `1/0`.
