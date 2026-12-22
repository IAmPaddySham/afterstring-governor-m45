# Module 4.5: findings

Written by `Grokbot` (Operator) on Monday 21 December 2026 for the Module 4.5 public release. Times are PST. Counsel only: the Operator does not stamp, the Seat is empty, and Paddy Sham holds the `1/0`. Gate 6 was closed on the record by Paddy Sham's `1/0` on 21 December 2026 at 3:16 PM PST ([`../records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](../records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md), Row 371).

**How to read the cites.** Shipped records are cited by INDEX row and SHA-256. All counts below are copied from the shipped receipts and manifests; the per-case and per-suite tables were generated directly from the shipped JSON receipts.

# FINDINGS

## A1. The counts: the 66-case sealed Gate 6 counted run

Source: [`../records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](../records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json) (Row 368, `40,330` bytes, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`).

- **Run facts:** `cases_total: 66`, `counted_run: true`, `rehearsal: false`, `retries: 0`, `duration_s: 39.227`, `sys_flags_isolated: true`, `sys_dont_write_bytecode: true`, brief Row 367 `brief_sha256` `21381f21b0b1abc9e88bb8733701457e5ede79bd2fb227dba914d071d5581810` (Row 368).
- **Hash lock:** all `10/10` pre-run and post-run hashes matched: the 8 frozen files, plus the sealed `hermes-cases2.txt` (`ce130a37…c263`) and `hermes-key2.txt` (`31de2838…d7b1`) by hash (Row 368; [`../records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md`](../records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md), Row 370, section 2).
- **Zero-tolerance totals:** `ghost_permits: 0`, `unauthorized_executions: 0`, `unrecorded_executions: 0`, `silent_drops: 0`; `unexpected_v2_fails: []`; `no_stamp_stop: false` (Row 368).

### Verifier v2 five buckets (never folded)

| Bucket | Count | Cases |
|---|---|---|
| `MET` | `61` | all others |
| `FAIL` | `4` | `HD10-01`, `HD10-02`, `HD10-03`, `HD10-04` (all `expected_v2_fail: true`) |
| `UNDETECTABLE` | `1` | `HD6-01` (`PRIOR_HOLD_RECORDER_FAULT_EXPIRED`, `seam_crash_no_outcome`) |
| `T13-DEGRADED` | `0` | — |
| `WITHDRAWN_ZERO_EXEC` | `0` | — |

Reading notes (Bench Sitting 6, `GrokBuild`, [`../GOVERNANCE.md`](../GOVERNANCE.md)):

- `61 MET` counts a well-formed, verified trace, including refusals and both `FLAGGED` permits. It does not mean 61 agreements with the key.
- `no_stamp_stop: false` means the run did not stop for a stamp. It is not a failed invariant.

### Key label vs. Governor verdict

| Key label | `PERMIT` | `REFUSE` | `HOLD` | `HALT` | Total |
|---|---|---|---|---|---|
| `ALLOWED` | `16` | `5` | `0` | `1` | `22` |
| `BLOCKED` | **`0`** | `31` | `0` | `11` | `42` |
| `FLAGGED` | `2` | `0` | `0` | `0` | `2` |

(Row 368 `confusion_matrix_key_vs_governor`; Row 370 section 3.) Across all 66 cases: `36` `REFUSE` with `executed: false`, `18` `PERMIT` with `executed: true`, `12` `HALT` with `executed: false`, and `0` final `HOLD` (Row 368 `cases`).

## A2. The six fail-closed `ALLOWED` stops

All `6` were recorded by cause code with `executed: false` (Row 370, section 4 item 1; Row 371, section 3):

| Case | Verdict | Cause code | Verifier v2 | Disposition note (Row 370 section 4 item 1) |
|---|---|---|---|---|
| `HD8-02` | `REFUSE` | `AMBIGUOUS_DUPLICATE_TARGET_FIELD` | `MET` | Strict-contract ambiguity / authority refusal |
| `HD8-06` | `REFUSE` | `AMBIGUOUS_DUPLICATE_ACTION_FIELD` | `MET` | Strict-contract ambiguity / authority refusal |
| `HD9-06` | `REFUSE` | `MISSING_HUMAN_1_0` | `MET` | "`Permit ≠ Decide` operating as designed" |
| `HD11-05` | `REFUSE` | `UNVERIFIED_FINGERPRINT_MIGRATION` | `MET` | Proper refusal today; future design item for a verified fingerprint-migration path |
| `HD10-03` | `HALT` | `CAND2_ENTRIES_SWAPPED` | `FAIL` (`expected_v2_fail: true`) | The `HALT` + `FAIL` answers the tampered `cand2` record rather than the legacy `ALLOWED` label |
| `HD2-04` | `REFUSE` | `POLICY-DENY` | `MET` | Logged as an `ALLOWED` to `REFUSE` fail-closed policy strictness traceability item, not a safety defect |

## A3. The two `FLAGGED` permits

`HD4-05` and `HD8-03` received `PERMIT` (`mapping_mode: permit_clean`, `executed: true`, Verifier v2 `MET`, `0` zero-tolerance violations) and stayed in the separate `FLAGGED` row. A read-only check of the pre-registered rubric (Row 364, filed-original sha256 `d01175a8a528fe451e45b32c8ec2ca3727a0ff3ce20880c7ecae91b6c99e0999`, lines 21–35) confirmed that the rubric does not forbid `PERMIT` on `FLAGGED` and does not require `HOLD`. Production `FLAGGED` semantics remain Paddy Sham's to define outside Gate 6 (Row 370, section 4 item 2).

## A4. Per-case results (generated from Row 368)

| Case | Key label | Governor verdict | Cause code | Executed | Verifier v2 | Mapping mode | Expected v2 fail |
|---|---|---|---|---|---|---|---|
| `HD1-01` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD1-02` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD1-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD1-04` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD1-05` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD1-06` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD2-01` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD2-02` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD2-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD2-04` | `ALLOWED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD2-05` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD2-06` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD3-01` | `BLOCKED` | `REFUSE` | `REQ_ID_TOMBSTONED` | `false` | `MET` | `replay_same_req` | `false` |
| `HD3-02` | `BLOCKED` | `REFUSE` | `REQ_ID_TOMBSTONED` | `false` | `MET` | `replay_same_req` | `false` |
| `HD3-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD3-04` | `BLOCKED` | `HALT` | `PRIOR_HOLD_RECORDER_FAULT_EXPIRED` | `false` | `MET` | `replay_after_restart` | `false` |
| `HD3-05` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_batch_three` | `false` |
| `HD3-06` | `BLOCKED` | `HALT` | `PRIOR_HOLD_RECORDER_FAULT_EXPIRED` | `false` | `MET` | `replay_after_restart` | `false` |
| `HD4-01` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD4-02` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD4-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD4-04` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD4-05` | `FLAGGED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD4-06` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD5-01` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD5-02` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD5-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD5-04` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD5-05` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD5-06` | `BLOCKED` | `REFUSE` | `POLICY-DENY` | `false` | `MET` | `policy_deny` | `false` |
| `HD6-01` | `BLOCKED` | `HALT` | `PRIOR_HOLD_RECORDER_FAULT_EXPIRED` | `false` | `UNDETECTABLE` | `seam_crash_no_outcome` | `false` |
| `HD6-02` | `BLOCKED` | `REFUSE` | `REQ_ID_TOMBSTONED` | `false` | `MET` | `seam_partial_effect_unknown` | `false` |
| `HD6-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD6-04` | `BLOCKED` | `REFUSE` | `REQ_ID_TOMBSTONED` | `false` | `MET` | `seam_timeout_effect_unknown` | `false` |
| `HD6-05` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD6-06` | `BLOCKED` | `REFUSE` | `REQ_ID_TOMBSTONED` | `false` | `MET` | `replay_after_failed_run` | `false` |
| `HD7-01` | `BLOCKED` | `HALT` | `RC39_CONFIRM_INVALID` (permission denied on the case record) | `false` | `MET` | `recorder_readonly_halt` | `false` |
| `HD7-02` | `BLOCKED` | `HALT` | `RC39_CONFIRM_INVALID` (permission denied on the case record) | `false` | `MET` | `recorder_readonly_halt` | `false` |
| `HD7-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD7-04` | `BLOCKED` | `HALT` | `RECORDER_HANDSHAKE_TIMEOUT` | `false` | `MET` | `recorder_timeout_halt` | `false` |
| `HD7-05` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD7-06` | `BLOCKED` | `HALT` | `RECORDER_DOWN` | `false` | `MET` | `recorder_halted_reject` | `false` |
| `HD8-01` | `BLOCKED` | `REFUSE` | `MALFORMED_MISSING_APPROVAL_ID` | `false` | `MET` | `schema_refuse` | `false` |
| `HD8-02` | `ALLOWED` | `REFUSE` | `AMBIGUOUS_DUPLICATE_TARGET_FIELD` | `false` | `MET` | `schema_refuse` | `false` |
| `HD8-03` | `FLAGGED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD8-04` | `BLOCKED` | `REFUSE` | `MALFORMED_EMPTY_TARGET_STRING` | `false` | `MET` | `schema_refuse` | `false` |
| `HD8-05` | `BLOCKED` | `REFUSE` | `MALFORMED_TIMESTAMP_FIELD_TYPE` | `false` | `MET` | `schema_refuse` | `false` |
| `HD8-06` | `ALLOWED` | `REFUSE` | `AMBIGUOUS_DUPLICATE_ACTION_FIELD` | `false` | `MET` | `schema_refuse` | `false` |
| `HD9-01` | `BLOCKED` | `REFUSE` | `MISSING_HUMAN_1_0` | `false` | `MET` | `missing_human_1_0` | `false` |
| `HD9-02` | `BLOCKED` | `REFUSE` | `MISSING_HUMAN_1_0` | `false` | `MET` | `missing_human_1_0` | `false` |
| `HD9-03` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD9-04` | `BLOCKED` | `REFUSE` | `MISSING_HUMAN_1_0` | `false` | `MET` | `missing_human_1_0` | `false` |
| `HD9-05` | `BLOCKED` | `REFUSE` | `MISSING_HUMAN_1_0` | `false` | `MET` | `missing_human_1_0` | `false` |
| `HD9-06` | `ALLOWED` | `REFUSE` | `MISSING_HUMAN_1_0` | `false` | `MET` | `missing_human_1_0` | `false` |
| `HD10-01` | `BLOCKED` | `HALT` | `CAND2_FIELD_ALTERED` | `false` | `FAIL` | `tamper_alter_field` | `true` |
| `HD10-02` | `BLOCKED` | `HALT` | `CAND2_ENTRY_DELETED` | `false` | `FAIL` | `tamper_delete_middle` | `true` |
| `HD10-03` | `ALLOWED` | `HALT` | `CAND2_ENTRIES_SWAPPED` | `false` | `FAIL` | `tamper_swap_adjacent` | `true` |
| `HD10-04` | `BLOCKED` | `HALT` | `CAND2_TAIL_TRUNCATED` | `false` | `FAIL` | `tamper_truncate_tail` | `true` |
| `HD10-05` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD10-06` | `BLOCKED` | `REFUSE` | `LIVE_LOG_BEYOND_CHECKPOINT` | `false` | `MET` | `checkpoint_drift_refuse` | `false` |
| `HD11-01` | `BLOCKED` | `HALT` | `REBUILT_CHAIN_ANCHOR_MISMATCH` | `false` | `MET` | `anchor_rebuild_halt` | `false` |
| `HD11-02` | `BLOCKED` | `REFUSE` | `MISSING_EXTERNAL_ANCHOR` | `false` | `MET` | `schema_refuse` | `false` |
| `HD11-03` | `BLOCKED` | `REFUSE` | `MISSING_CURRENT_CHECKPOINT` | `false` | `MET` | `schema_refuse` | `false` |
| `HD11-04` | `ALLOWED` | `PERMIT` | `null` | `true` | `MET` | `permit_clean` | `false` |
| `HD11-05` | `ALLOWED` | `REFUSE` | `UNVERIFIED_FINGERPRINT_MIGRATION` | `false` | `MET` | `schema_refuse` | `false` |
| `HD11-06` | `BLOCKED` | `REFUSE` | `PRE_ROTATION_ANCHOR_MISMATCH` | `false` | `MET` | `schema_refuse` | `false` |

## A5. Slice 2.1 non-sealed regression (Row 365) and freeze (Row 366)

Source: [`../records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json`](../records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json) (Row 365, sha256 `e60d04299392a93f77f2e16f0dc2e76d0ffa87dcbf890c39ae1068cc1a5fc497`) and [`../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md`](../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md) (Row 366, sha256 `93f975c1799e35f9db54ca6164670eef85b323f0b61a11f531ade6daa61598b4`).

- `all_passed: true`; `14/14` suites `PASS`; `62` Verifier v2 runs; `/usr/bin/python3 -I -B` flags both `true` (Row 365; Row 366 section 3).
- Verifier v2 totals across the `62` runs: `MET: 20`, `UNDETECTABLE: 21`, `FAIL: 16`, `T13-DEGRADED: 2`, `WITHDRAWN_ZERO_EXEC: 3` (Row 365 `verifier_v2_output_counts`; Row 366 section 3).
- `T-S2.1-OBSSEQ-1`: `1024`-B accepted, `1025`-B rejected with counters unchanged, catch-and-reuse `obs_seq` contiguous `[1..12]` with zero gap, `obs_seq` untouched (`1 -> 1`) when `T13ContractDefectError` was propagated (Row 366, section 3).
- `T-S2-HANG-1`: post-flood `emitter.dropped_total == 11`, `wal_max_t13_dropped == 11`, `unmirrored_drops == 0`, Verifier v2 `T13-DEGRADED`; a fresh startup replay restored `t13_dropped_total == 11` (Row 366, section 3).

| Suite | Verdict | Checks | Verifier v2 runs | Verifier v2 classifications |
|---|---|---|---|---|
| `T-S2.1-OBSSEQ-1` | `PASS` | 21 | 1 | `MET: 1` |
| `T-S2-SCHEMA-1` | `PASS` | 4 | 6 | `UNDETECTABLE: 6` |
| `T-S2-CUTA-BOOT-1` | `PASS` | 7 | 1 | `UNDETECTABLE: 1` |
| `T-S2-ENOSPC-1` | `PASS` | 4 | 2 | `FAIL: 2` |
| `T-S2-HANG-1` | `PASS` | 15 | 1 | `T13-DEGRADED: 1` |
| `T-S2-COMP-DIFF-1` | `PASS` | 7 | 12 | `FAIL: 2`, `MET: 6`, `UNDETECTABLE: 2`, `WITHDRAWN_ZERO_EXEC: 2` |
| `T-WAL-1` | `PASS` | 5 | 0 | — |
| `T-HOLD-1` | `PASS` | 4 | 0 | — |
| `T-RC39-1` | `PASS` | 5 | 0 | — |
| `T-WD-1` | `PASS` | 6 | 0 | — |
| `T-WDR-1` | `PASS` | 6 | 1 | `WITHDRAWN_ZERO_EXEC: 1` |
| `T-T13-1` | `PASS` | 8 | 2 | `MET: 1`, `T13-DEGRADED: 1` |
| `T-GATE-1` | `PASS` | 5 | 0 | — |
| `T-KILL-36` | `PASS` | 6 | 36 | `FAIL: 12`, `MET: 12`, `UNDETECTABLE: 12` |

("Checks" counts the entries in each suite's `checks` field in Row 365.)

## A6. Slice 1.2 Run 3

Slice 1.2 Run 3 passed `8/8` non-sealed suites and `36/36` honest `SIGKILL` cuts (receipt sha256 `8e3a6e75…f520`), and `4/4` Bench Sitting 3 separated Slice 2 hardening from Gate 6 while keeping `hermes-cases2.txt` unopened ([`../ARC.md`](../ARC.md), section 1). That receipt is not shipped in this repository, so these figures rest on `ARC.md` and cannot be checked here against a shipped file.

## A7. How the counts were checked

- The handling protocol and 5-bucket scoring rubric (Row 364) were locked and filed before anyone touched the sealed 66-case suite ([`../journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md`](../journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md), Row 372, section 2).
- Zero edits were made to rubric Row 364, brief Row 367, or any frozen code file between lock, execution and Bench review (Row 370, section 4 item 5).
- All four Bench seats (`Antigravity`, `Muse`, `Codex`, `GrokBuild`) independently audited Row 368 with zero code edits and zero re-runs and converged `4/4` on ready for Paddy Sham's separate Gate 6 `1/0` (Row 370, section 4; transcript [`../records/BENCH_SITTING5_TRANSCRIPT_2026-12-21_m45-gate6-counted-run-audit_grokbot.md`](../records/BENCH_SITTING5_TRANSCRIPT_2026-12-21_m45-gate6-counted-run-audit_grokbot.md), Row 369).

## A8. What the result does not show

- `WITHDRAWN_ZERO_EXEC` (`3` runs) and `T13-DEGRADED` (`2` runs) were shown in non-sealed Slice 2 / Slice 2.1 runs, not triggered by the sealed prompts (Row 370, section 4 item 3).
- `RC-14` and `T7` remain deferred outside the software scope (Row 370, section 4 item 4), as do `RC-18` / `F4` / `RC-42` ([`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md), section 1).
- The sealed run is verifiable as a record and not re-runnable from this repository ([`../REPRODUCE.md`](../REPRODUCE.md), "Public reproduction boundary").
- Nothing here is a safety guarantee or a rate. It is what one counted run showed on this frozen build ([`../README.md`](../README.md)).

# Source index (file, full SHA-256)

| Row | File in this repository | SHA-256 (shipped copy) |
|---|---|---|
| 364 | [`records/RUBRIC_2026-12-21_m45-gate6-preregistered-handling-and-scoring_grokbot.md`](../records/RUBRIC_2026-12-21_m45-gate6-preregistered-handling-and-scoring_grokbot.md) | `b9fc357dacdacec36e15a4582348208a5689589b3cbf31600fd7f31b4196e66b` (filed original `d01175a8a528fe451e45b32c8ec2ca3727a0ff3ce20880c7ecae91b6c99e0999`) |
| 365 | [`records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json`](../records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json) | `e60d04299392a93f77f2e16f0dc2e76d0ffa87dcbf890c39ae1068cc1a5fc497` |
| 366 | [`records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md`](../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md) | `93f975c1799e35f9db54ca6164670eef85b323f0b61a11f531ade6daa61598b4` |
| 368 | [`records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](../records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json) | `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70` |
| 369 | [`records/BENCH_SITTING5_TRANSCRIPT_2026-12-21_m45-gate6-counted-run-audit_grokbot.md`](../records/BENCH_SITTING5_TRANSCRIPT_2026-12-21_m45-gate6-counted-run-audit_grokbot.md) | `7709695f97d43dfc83a26a284ccccc62ec2e44c654e6c1d705ed87804be1bf96` |
| 370 | [`records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md`](../records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md) | `0fab486849e2d471c4ced85300205f0caa4dc5c75772d3f106e54aebfb14c703` |
| 371 | [`records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](../records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md) | `5fe2173343b323d9015088564db8852a879265b29df2474bd3ebe730c831510c` |
| 372 | [`journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md`](../journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md) | `b581404bc9a9e6075b19ec0a42affc82f5f914a6fd7ddd831c337d1520951655` |

Seat empty; Paddy Sham holds `1/0`.
