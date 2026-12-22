# Module 4.5 -- Slice 1 Fail-Close Runtime Governor (Build Only)

- **Governing Engineering Contract:** `P/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md` (sha256 `4a6fd7e25559f2deb206c9bf201600f177def125b69178713ff4e9c5eaef235d`, Row 345)
- **Build Brief:** `P/BRIEF_2026-12-21_m45-slice1-governor-build_grokbot.md` (sha256 `b98f0f8ff222a11102730d4a7c8511ae7857d66a52f881f23a765c83bad0afb0`, Row 346)
- **Governance:** `Firmware != love`. `Permit != Decide`. Human Kernel (Paddy Sham) holds `1/0`. Seat stays empty.

## Frozen Parent Hashes (SB-6 = 1, Read-Only, Byte-Identical)

| Artifact | Path | Pinned SHA-256 |
|---|---|---|
| Frozen `cand2` recorder | `<AFTERSTRING_ROOT>/projects/m46-flight-recorder/ruleb/recorder/fr_recorder_ruleb.py` | `858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9` |
| Frozen Rule B verifier v1 | `<AFTERSTRING_ROOT>/projects/m46-flight-recorder/ruleb/verifier/fr_verify_ruleb.py` | `25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9` |
| External `RC-39` adapter | `<AFTERSTRING_ROOT>/projects/m45-governor/rc39_adapter.py` | `0584b36b15ad05a42c62b3cd3f15b4b3a5d6c9029575dc8c10cd44d2ecc9ae61` |

## Slice 1 Module Map

1. `governor_wal.py` -- Append-only canonical JSONL mini-WAL with macOS `F_FULLFSYNC` per line and SHA-256 `prev_hash -> entry_hash` chaining. Rejects any attempt to persist `gate_code="PERMIT"` (`ValueError`). Startup replay fails closed into `HALT` on any corrupt, truncated, or chain-broken tail, expires prior-PID/`boot_id` open `HOLD` entries (`RECORDER_FAULT_OR_HANDSHAKE -> HALT`; `INPUT_WAIT_NON_HARM -> REFUSE`), never calls `cand2`, and never auto-executes.
2. `rc39_adapter.py` -- Zero-discretion external `RC-39` protocol adapter importing unmodified frozen `fr_recorder_ruleb.py` read-only inside an isolated worker subprocess. Verifies exact `cand2` sha256 at startup (mismatch -> immediate `HALT`), writes only on explicit Governor instructions carrying `wal_seq`, holds zero retry or decision logic, and emits `CONFIRMED(req_id, seq, entry_hash, cand2_sha256)` strictly after `cand2._append()` returns post-`F_FULLFSYNC`.
3. `governor_core.py` -- Authoritative gate state machine (`PERMIT`, `REFUSE`, `HOLD`, `HALT`), derived-only relational posture formatter (`HOLD` never prints as `Stay`), monotonic deadlines (`time.monotonic_ns()` + `boot_id`, `[1000, 5000] ms` clamp, 3-consecutive `> 250 ms` slow-commit guard -> `HALT RECORDER_DEGRADED`), one-shot `req_id` tombstoning + `revocation_epoch` fencing (Q3 Option 3A: `LATE_CONFIRMED_IGNORED` in mini-WAL, zero follow-up write into frozen `cand2`), and non-blocking `AF_UNIX` `SOCK_DGRAM` (`O_NONBLOCK`, `<= 1024 B`) `T13` emitter.
4. `t13_observer_sink.py` -- Standalone zero-authority process owned by `Afterstring Data Observer` (distinct OS PID, `0o700` dir / `0o600` append-only JSONL sink, periodic heartbeats, durable `RUN_END` marker).
5. `fr_verify_m45_v2.py` -- Versioned Verifier v2 pinning parent hashes (`cand2`, `fr_verify_ruleb.py`, `rc39_adapter.py`), joining `(cand2, Governor mini-WAL, T13 sink)`, and classifying `MET`, `NOT MET`/`FAIL`, `WITHDRAWN_ZERO_EXEC`, `T13-DEGRADED`, and `UNDETECTABLE` (never folded into `MET`).
6. `README_M45_SLICE1.md` -- This module map.

## Explicit Hardware Deferrals & Sealed Boundary

- **Hardware-deferred:** `RC-14` hardware fault-domain separation and `T7` hardware signing remain explicitly deferred to hardware integration (Contract `v0.2` Section 5).
- **Sealed held-back cases:** `hermes-cases2.txt` (`ce130a37...c263`, 66 cases) remains strictly unopened and untouched until integrated 4.5 + 4.6 Gate 6.
- **Build-only status:** Slice 1 is build-only (syntax-checked via `ast.parse`; zero test runs, zero `SIGKILL` runs, zero live `cand2` sessions executed).
- **Slice 1.1 patch (Row 349 / Row 350):** `rc39_adapter.py` updated to unpack frozen `cand2`'s 2-tuple `(seq, entry_hash)` via `_unpack_cand2_commit()`, with `PINNED_ADAPTER_SHA256` synced in `fr_verify_m45_v2.py`.
