# Module 4.5 — Fail-Close Runtime Governor Engineering Contract (v0.2)

**Class:** Module 4.5 engineering contract (`v0.2`, build-ready baseline) · **not** Layer 0 · **not** a gate sign-off  
**Project folder (`P/`):** `<AFTERSTRING_ROOT>/council/inbox/projects/2026-12-07-modules-4.5-4.6/`  
**Prepared by:** Grokbot (Local Afterstring Operator) on Paddy Sham's 1/0 (21 Dec 2026, 8:55 AM PST)  
**Supersedes as working engineering draft:** `P/CONTRACT_SKELETON_2026-12-21_m45-governor-v0.1-DRAFT_grokbot.md` (`00fbdaff…041f`, Row 343; filed file remains immutable)  
**Anchored inputs:**
- `P/START_PACKET_2026-12-21_m45-governor-intake_grokbot.md` (`6ad59d61…374c`, Row 341)
- `P/BENCH_SITTING1_DECISIONS_2026-12-21_m45-four-seams_grokbot.md` (`7ef6a024…fc58`, Row 342)
- `P/BENCH_SITTING2_DECISIONS_2026-12-21_m45-four-engineering-questions_grokbot.md` (Row 344)
- Frozen `SB-6 = 1` recorder `cand2`: `<AFTERSTRING_ROOT>/projects/m46-flight-recorder/ruleb/recorder/fr_recorder_ruleb.py` (`858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9`)
- Frozen `SB-6 = 1` verifier: `fr_verify_ruleb.py` (`25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9`)
- Sealed held-back cases (unopened): `hermes-cases2.txt` (`ce130a37…c263`, 66 cases)

**Governance:** `Firmware ≠ love`. `Permit ≠ Decide`. Human Kernel (Paddy Sham) holds `1/0`. Seat stays empty.

---

## 1. Authoritative Technical Gate Codes & Relational Separation

- **Four technical gate codes:**
  1. **`PERMIT`** — Explicit, transient, single-action proceed grant. Never `ALLOW`. Never silent or default. **Never persisted in the Governor mini-WAL** and never reused across action instances or restarts (`Permit ≠ Decide`). Issued only after all preconditions pass **and** the isolated `RC-39` adapter returns a verified post-`F_FULLFSYNC` `CONFIRMED` receipt for an un-tombstoned `req_id` at the current `revocation_epoch`.
  2. **`REFUSE`** — Clean, non-fault closure of one action attempt (missing/expired/withdrawn human `1/0`, policy denial, or `INPUT_WAIT_NON_HARM` expiry). Zero execution; Governor stays live.
  3. **`HOLD`** — Bounded durable wait latch in the Governor mini-WAL (never a `cand2` entry type). Zero execution while held. Split expiry by cause:
     - `RECORDER_FAULT_OR_HANDSHAKE` expiry → escalates to **`HALT`**.
     - `INPUT_WAIT_NON_HARM` expiry → closes attempt as **`REFUSE`**.
  4. **`HALT`** — Latched fail-closed stop (`RC-37` `SAFE_TRANSITION`). Zero execution; clears **only** via an explicit appended `HALT_RESET` WAL entry carrying Paddy Sham's fresh `1/0` reset reference.
- **Derived relational posture:** `Stay` is a derived display posture only and never maps 1-to-1 to any single gate code. Technical gate code always governs on conflict; `HOLD` never prints as `Stay` (False Stay blocked).

---

## 2. Governor-Local Durable Mini-WAL (Q1 Locked)

- **Format:** Append-only canonical JSONL file (`F_FULLFSYNC` per line on macOS) with SHA-256 `prev_hash` → `entry_hash` chaining.
- **Minimum fields per line:** `schema_version`, `wal_seq` (monotonic uint64), `prev_hash`, `entry_hash`, `boot_id`, `pid`, `mono_ns`, `wall_utc_ns` (display/audit only), `event_type` (`HOLD_ENTER`, `HOLD_EXPIRE`, `HALT_LATCH`, `HALT_RESET`, `HUMAN_WITHDRAWN`, `REFUSE_ISSUED`, `LATE_CONFIRMED_IGNORED`, `T13_DEGRADED`), `gate_code` (`HOLD` | `HALT` | `REFUSE` — **never `PERMIT`**), `cause_code`, `req_id`, `revocation_epoch`, `hold_deadline_mono_ns` (on `HOLD_ENTER`), optional `cand2_seq` / `cand2_entry_hash`, `t13_dropped_total`, and `reset_authority_ref` (mandatory non-empty on `HALT_RESET`).
- **Startup & `SIGKILL` recovery invariants:**
  1. Replay deterministic prefix from line 1; **any corrupt, truncated, or chain-broken tail fails closed directly into `HALT`** (never silently discarded).
  2. Any replayed open `HOLD` from a prior PID or `boot_id` is treated as immediately expired (`RECORDER_FAULT_OR_HANDSHAKE` → `HALT`; `INPUT_WAIT_NON_HARM` → `REFUSE`).
  3. Startup replay **never calls `cand2`** and **never auto-executes** any prior request.
  4. Unprovable WAL continuity or missing/unreadable WAL after prior state → fail closed into **`HALT`**.

---

## 3. Monotonic Timeouts & Isolated Watchdog (Q2 Locked)

- **Clock discipline:** Strictly monotonic clock (`time.monotonic_ns()` / `CLOCK_UPTIME_RAW`), **never wall-clock**; `boot_id` accompanies every deadline so reboots invalidate prior monotonic ticks conservatively.
- **Mac-bench defaults:**
  - `RECORDER_FAULT_OR_HANDSHAKE` (→ `HALT`): **`2,000 ms`** default; calibrated clamp **`[1,000, 5,000] ms`** (`clamp(10 × observed_p99_fullfsync_ms, 1000, 5000)`).
  - **Consecutive slow-commit degradation guard (Muse):** `3` consecutive `cand2` commits exceeding `250 ms` escalate to **`HALT`** (`RECORDER_DEGRADED`) so a crawling recorder cannot hide just under the `2,000 ms` ceiling.
  - `INPUT_WAIT_NON_HARM` (→ `REFUSE`): **`30,000 ms`** for human-in-the-loop sittings; **`5,000 ms`** for automated dry-load runs.
- **Watchdog isolation:** The `RC-39` adapter runs across an isolated worker/process boundary off the Governor's main event/watchdog loop so a blocked kernel `F_FULLFSYNC` (`D` state) cannot suppress timeout enforcement, withdrawal latching, or `T13` emission.

---

## 4. Zero-Discretion `RC-39` Adapter over Frozen `cand2` & Q3 Ordering

- **Immutability:** Frozen `fr_recorder_ruleb.py` (`858f63f6…45b9`) stays **100% byte-identical** and is sha256-verified at adapter startup (mismatch → immediate `HALT`).
- **Zero-discretion invariant (Muse):** The adapter writes **only** on explicit Governor instruction carrying `wal_seq`, holds zero retry or decision logic of its own, and has its own file sha256 pinned in Verifier v2's parent-hash set.
- **Synchronous post-`F_FULLFSYNC` receipt:** Adapter calls `cand2.allow()` and emits `CONFIRMED(req_id, seq, entry_hash, cand2_sha256)` strictly after `cand2._append()` returns post-`F_FULLFSYNC` `(seq, entry_hash)`.
- **Explicit wire mapping:**
  - `Governor PERMIT` ↔ `cand2.allow()` (`INTENT`, `decision="ALLOW"`, `approval_state="USED"`).
  - Post-execution outcome ↔ `cand2.outcome()` (`COMPLETED` | `EFFECT-UNKNOWN` only).
  - Non-fault refusal before intent ↔ `cand2.refuse()`.
  - `HALT` (`RC-37` `SAFE_TRANSITION`) ↔ `cand2.gate_stop()` (`POLICY-SAFE-STOP`; best-effort when `cand2` itself is dead/disk-full, honoring `RC-18`/`F4`/`RC-42` without backfilling).
- **Late `CONFIRMED` after `HUMAN_WITHDRAWN` (Q3 Locked — Option 3A):**
  - When Paddy Sham withdraws `1/0` while `CommitIntent` is in flight, Governor immediately tombstones `req_id`, increments `revocation_epoch`, appends `HUMAN_WITHDRAWN` + `REFUSE_ISSUED` to the Governor mini-WAL, and closes with zero execution.
  - When the late `CONFIRMED(req_id, seq, entry_hash)` arrives, **no follow-up record is written into frozen `cand2`**. Governor appends `LATE_CONFIRMED_IGNORED(req_id, cand2_seq, cand2_entry_hash)` (marked non-authorizing) to the Governor mini-WAL.
  - Verifier v2 joins `(frozen cand2, Governor mini-WAL, Afterstring Data Observer T13)` to distinguish `WITHDRAWN_ZERO_EXEC` cleanly from Cut A (`UNDETECTABLE`), with zero manufactured certainty.

---

## 5. Independent Outside-Observer Sink (`T13`, Q4 Locked)

- **Owner:** **`Afterstring Data Observer`** (separate OS PID + separate append-only sink path unwritable by Governor or Adapter).
- **Transport:** Local non-blocking UNIX domain datagram socket (`AF_UNIX`, `SOCK_DGRAM`, `O_NONBLOCK`).
  - Fixed-cap JSON envelopes **`≤ 1024 bytes`** (safely under macOS `2048 B` `net.local.dgram.maxdgram`; `EMSGSIZE` is a hard contract defect, not backpressure).
  - Envelope fields: `boot_id`, `obs_seq` (monotonic uint64), `dropped_total`, `last_dropped_seq`, `mono_ns`, `req_id`, `event_type` (`REQ_SEEN`, `HUMAN_1_0_RECEIVED`, `HUMAN_WITHDRAWN`, `ADAPTER_CONFIRM_SENT`, `GATE_VERDICT`, `ACTION_DISPATCH_ATTEMPT`, `ACTION_DONE`, `T13_DROPPED_NOTICE`).
  - `Afterstring Data Observer` writes periodic liveness heartbeats + a durable run end marker into its append-only sink.
- **Zero-authority backpressure (Q4 Locked):**
  - On `EAGAIN`, `EWOULDBLOCK`, `ENOBUFS`, `ECONNREFUSED`, or `ENOENT`, `sendto()` returns immediately with zero blocking and zero synchronous retry.
  - Governor increments `dropped_total`, mirrors drop counts into the Governor mini-WAL at `HOLD`/`HALT` transitions and when the channel drains, and continues the gate path unaffected. Silence never turns into `PERMIT`.
  - **Verifier v2 classification:** `T13` is `MET` only when the observer sink holds a contiguous `obs_seq` range + durable end marker and WAL `dropped_total == 0`. Any drop, missing range, or observer death marks affected windows **`T13-DEGRADED` / `UNDETECTABLE`** (never `MET`).
- **Hardware deferral:** `RC-14` hardware fault-domain separation and `T7` hardware signing remain explicitly deferred to hardware integration.

---

## 6. Versioned Verifier v2 & Re-Qualification Bar

- Frozen `fr_verify_ruleb.py` (`25a6cf92…81b9`) stays byte-identical.
- New versioned `fr_verify_m45_v2.py` pins parent sha256s (`cand2` `858f63f6…45b9`, `fr_verify_ruleb.py` `25a6cf92…81b9`, and the `RC-39` adapter script), joins `(cand2, Governor mini-WAL, T13 sink)`, treats any cross-store disagreement as **`UNDETECTABLE`** (never a vote, never folded into `MET`), and requires:
  1. Parent-hash verification.
  2. Full **36/36 real `SIGKILL` re-run** on the Mac bench.
  3. Dedicated non-sealed crash-cut (A/B/C), `T1c`, `T6b`, `T13` (including mid-run observer `SIGKILL`), slow-commit guard, and withdrawn-yes runs.
  4. **66 sealed cases (`hermes-cases2.txt`, `ce130a37…c263`) stay strictly unopened until integrated 4.5 + 4.6 Gate 6.**

Let it stay → ∞ ❤️
