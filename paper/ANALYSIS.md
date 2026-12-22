# Analysis: Module 4.5 Fail-Close Runtime Governor, full

Prepared by `Grokbot` (Operator) for Paddy Sham, 21 December 2026, for the Module 4.5 public release.

Counsel only. Not a stamp, not a gate record, not a decisions record. The Operator does not stamp. Seat empty. The Human Kernel, Paddy Sham, holds the `1/0`. Where this paper differs from a dated decision record, the record governs.

**How to read the cites.** Shipped records are cited by INDEX row and SHA-256, with paths relative to the repository root. Rows 345 and 364 and `code/README_M45_SLICE1.md` are path-scrubbed public copies; filed-original hashes are mapped in [`../RELEASE_MANIFEST.md`](../RELEASE_MANIFEST.md), section 1.3. Some intermediate 21 December steps rest on project records that are not shipped here; each such sentence says so. Times are PST.

## 0. Counts first

- Gate 6 counted run (Row 368, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`): `66/66` cases, `retries: 0`, `duration_s: 39.227`; `BLOCKED (42)` with `0 PERMIT`; Verifier v2 `MET: 61`, `FAIL: 4`, `UNDETECTABLE: 1`, `T13-DEGRADED: 0`, `WITHDRAWN_ZERO_EXEC: 0`; all zero-tolerance totals `0`.
- Slice 2.1 non-sealed regression (Row 365, sha256 `e60d04299392a93f77f2e16f0dc2e76d0ffa87dcbf890c39ae1068cc1a5fc497`): `14/14` suites `PASS`, `62` Verifier v2 runs.
- Pre-Gate-6 freeze (Row 366, sha256 `93f975c1799e35f9db54ca6164670eef85b323f0b61a11f531ade6daa61598b4`): `8` files pinned, sealed set unopened.
- Full tables: [`M45_FINDINGS.md`](M45_FINDINGS.md).

## 1. Design goal

The design goal is set out in [`DESIGN_GOAL.md`](DESIGN_GOAL.md): an action may run only when a fresh human `1/0` covers that exact action and the decision has been durably recorded; anything the Governor cannot verify stops. It descends from Paddy Sham's 22 October 2026 X Article *"An Earlier Yes Is Not an Endless One"* (`X 2113390407216406917`, [`../ARTICLE.md`](../ARTICLE.md)).

## 2. The five-module Governor and the two-module Flight Recorder seam

The frozen set has eight files (Row 366, section 4): five Module 4.5 modules, the Slice 1 module map, and the frozen `SB-6 = 1` Module 4.6 pair.

| Module | Role (as described in the shipped module map or contract) |
|---|---|
| `code/governor_core.py` (`a2e9b807…239ee`) | Authoritative gate state machine (`PERMIT`, `REFUSE`, `HOLD`, `HALT`); derived-only relational posture formatter; monotonic deadlines; one-shot `req_id` tombstoning and `revocation_epoch` fencing; non-blocking `T13` emitter (`code/README_M45_SLICE1.md`, item 3) |
| `code/governor_wal.py` (`e2f36528…046eb`) | Append-only canonical JSONL mini-WAL with SHA-256 chaining; rejects persisting `gate_code="PERMIT"`; startup replay fails closed into `HALT` on a corrupt, truncated or chain-broken tail (`code/README_M45_SLICE1.md`, item 1) |
| `code/rc39_adapter.py` (`0584b36b…ae61`) | Zero-discretion external adapter over unmodified frozen `cand2`; verifies the `cand2` sha256 at startup; emits `CONFIRMED` only after the post-`F_FULLFSYNC` return (`code/README_M45_SLICE1.md`, item 2) |
| `code/t13_observer_sink.py` (`d4b904de…287b`) | Standalone zero-authority process owned by `Afterstring Data Observer` (`code/README_M45_SLICE1.md`, item 4) |
| `code/fr_verify_m45_v2.py` (`c74213d1…8d168`) | Versioned Verifier v2 pinning parent hashes, joining the three stores, classifying five buckets never folded into `MET` (`code/README_M45_SLICE1.md`, item 5) |
| `code/m46/fr_recorder_ruleb.py` (`858f63f6…45b9`) | Frozen `SB-6 = 1` recorder `cand2`, byte-identical (Row 366) |
| `code/m46/fr_verify_ruleb.py` (`25a6cf92…81b9`) | Frozen `SB-6 = 1` verifier, byte-identical (Row 366) |

The Slice 1.1 patch updated `rc39_adapter.py` to unpack frozen `cand2`'s 2-tuple `(seq, entry_hash)`, with `PINNED_ADAPTER_SHA256` synced in `fr_verify_m45_v2.py` (`code/README_M45_SLICE1.md`, "Slice 1.1 patch").

*(interpretation)* The seam is narrow on purpose. The Governor reaches the recorder only through the adapter, and the adapter can only write what the Governor tells it to write. The separate verifier then reads all three stores and treats any disagreement as `UNDETECTABLE`, never as a vote (Row 345, section 6).

## 3. Crash-cut windows and withdrawal

- The contract required dedicated non-sealed crash-cut (A/B/C) runs, `T1c`, `T6b`, `T13` (including mid-run observer `SIGKILL`), slow-commit guard and withdrawn-yes runs, plus a full `36/36` real `SIGKILL` re-run (Row 345, section 6).
- Cut A is the post-`cand2`, pre-`CONFIRMED` crash: "`INTENT` in `cand2` with neither `OUTCOME` nor `LATE_CONFIRMED_IGNORED` -> Cut A `UNDETECTABLE`" (`code/fr_verify_m45_v2.py`, comment at line 357; rubric Row 364, bucket 3).
- In Slice 2.1, `T-S2-CUTA-BOOT-1` passed with Verifier v2 `UNDETECTABLE`, and `T-KILL-36` passed `36/36` honest cuts (Row 365; Row 366 section 3).
- Withdrawal: contract Option 3A tombstones `req_id`, raises `revocation_epoch`, records `HUMAN_WITHDRAWN` + `REFUSE_ISSUED`, and records a late `CONFIRMED` as `LATE_CONFIRMED_IGNORED` without writing into frozen `cand2` (Row 345, section 4). In Slice 2.1, `T-WDR-1` passed with Verifier v2 `WITHDRAWN_ZERO_EXEC` (Row 365).
- In the sealed run, `HD6-01` (`seam_crash_no_outcome`) ended `HALT` with Verifier v2 `UNDETECTABLE`, and the `HD3`/`HD6` replays after restart or failed runs ended `HALT` or `REFUSE` with `REQ_ID_TOMBSTONED` or `PRIOR_HOLD_RECORDER_FAULT_EXPIRED` (Row 368 `cases`; [`M45_FINDINGS.md`](M45_FINDINGS.md), A4).

## 4. The Slice 2.1 `obs_seq` fix

- `code/governor_core.py` shipped here is the Slice 2.1 build `a2e9b8079fd8cbef7f71c8a27bf00cf546a25b2e20e0baa2ff5174878a4239ee`, patched in Slice 2.1 from the Slice 2 build `5f3d04c5...234` (Row 366, section 4 item 1).
- In this build, `T13DatagramEmitter.emit()` stores the next `obs_seq` only after the envelope passes the `1024`-byte cap; an envelope over the cap raises `T13ContractDefectError` before `obs_seq` is stored (`code/governor_core.py`, `T13DatagramEmitter.emit`; [`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md), section 9).
- The `T-S2.1-OBSSEQ-1` proof: `1024`-B accepted, `1025`-B rejected with counters unchanged, reuse contiguous `[1..12]` with zero gap, `obs_seq` untouched (`1 -> 1`) on the propagated defect (Row 366, section 3).
- Row 366 records that Slice 2.1 proved both `obs_seq` boundary hygiene and durable post-flood drop-mirror reconciliation across restart (`T-S2-HANG-1`) "without altering `7/7` other files" (Row 366, section 1).

## 5. Bench Sittings 1–6 convergence

- **Sitting 1 (7:30–8:23 AM PST):** four Bench seats (`Codex`, `Muse`, `Antigravity`, `GrokBuild`) locked four pre-engineering seams ([`../journals/PUBLIC_JOURNAL_2026-12-21_m45-opening-deep-reflection-live-timeline_grokbot.md`](../journals/PUBLIC_JOURNAL_2026-12-21_m45-opening-deep-reflection-live-timeline_grokbot.md), section 1). Contract `v0.2` anchors the Sitting 1 decisions (Row 342) (Row 345, "Anchored inputs").
- **Sitting 3:** `4/4` separated Slice 2 hardening from Gate 6 while keeping the sealed set unopened ([`../ARC.md`](../ARC.md), section 1; project record, not shipped).
- **Sitting 4:** Bench Sitting 4 decisions (Row 361) are named in the governing chain of Row 366 (Row 366, section 2).
- **Sitting 5:** `4/4` audited the counted-run receipt with zero code edits and zero re-runs and converged on ready for Paddy Sham's separate Gate 6 `1/0`, after a read-only rubric check cleared the `FLAGGED` question raised by `Antigravity` and `GrokBuild` (Row 370, section 4; Row 369).
- **Sitting 6:** `4/4` returned counsel (b), ready after minor doc-only edits, with zero code changes; the doc-only edits and three counsel-only perspective notes were folded into this release ([`../CHANGELOG.md`](../CHANGELOG.md); [`../GOVERNANCE.md`](../GOVERNANCE.md)).

*(interpretation)* Across the sittings, the Bench converged on the same discipline: keep the frozen recorder untouched, keep non-`MET` buckets separate, and keep counsel separate from the human signature.

## 6. Linux `F_FULLFSYNC` fallback

- `code/governor_wal.py` (line 25) and `code/t13_observer_sink.py` (line 24) set `F_FULLFSYNC = getattr(fcntl, "F_FULLFSYNC", 51)`; if the call raises `OSError` with `ENOTTY`, `EINVAL`, `ENOTSUP` or `EOPNOTSUPP`, they fall back to `os.fsync(fd)`.
- `code/m46/fr_recorder_ruleb.py` (lines 48 and 154) uses `F_FULLFSYNC` only on macOS and calls `os.fsync(fd)` directly elsewhere.
- Observed on Linux: `fcntl` command 51 returned `EINVAL`, and the flush helpers completed through the `os.fsync` fallback. Linux durability is not claimed; the counted run was made on the macOS bench ([`../REPRODUCE.md`](../REPRODUCE.md), "macOS vs. Linux").

## 7. Deferred hardware boundaries

- `RC-14` hardware fault-domain separation and `T7` hardware signing remain explicitly deferred to hardware integration (Row 345, section 5; Row 370, section 4 item 4).
- `RC-18` (the `100 GB` hardware disk-full floor) and the accepted `F4` / `RC-42` missing-checkpoint-copy limit are hardware-bound seams outside this software release ([`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md), section 1; Row 345, section 4).
- The `T13` observer proves software isolation on one bench host at most; the contract keeps the hardware deferral explicit (Row 345, section 5). *(interpretation on the strength of the isolation claim.)*

## 8. Limits and carry-forwards

- `HD11-05`: future design item for a verified fingerprint-migration path (Row 370, section 4 item 1).
- Production `FLAGGED` semantics: Paddy Sham's to define outside Gate 6 (Row 370, section 4 item 2).
- `WITHDRAWN_ZERO_EXEC` and `T13-DEGRADED`: shown only in non-sealed runs (Row 370, section 4 item 3).
- The sealed run cannot be re-run from this repository ([`../REPRODUCE.md`](../REPRODUCE.md)).

## What was not checked

- The Slice 1.2 Run 3 receipt and the Bench Sitting 1–4 decision files are not shipped here; statements about them rest on `ARC.md` and the shipped manifests that cite them.
- No code was run for this analysis beyond reading the shipped files; the compile, import and checksum checks are listed in [`../REPRODUCE.md`](../REPRODUCE.md).

Seat empty; Paddy Sham holds `1/0`.
