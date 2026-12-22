# Claims and limits: Module 4.5 Fail-Close Runtime Governor

Status: **Gate 6 CLOSED on the record by Paddy Sham's explicit Human Kernel `1/0` on Monday, 21 December 2026 at 3:16 PM PST** ([`records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md), Row 371, sha256 `5fe2173343b323d9015088564db8852a879265b29df2474bd3ebe730c831510c`). Observed results only. The full list of known issues is [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md).

## Shown (one counted blind run, 21 December 2026)

Source for every row unless noted: the Gate 6 counted-run receipt [`records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json) (Row 368, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`).

| Claim | Evidence |
|---|---|
| One counted blind run over `66/66` sealed cases: `counted_run: true`, `rehearsal: false`, `retries: 0`, `duration_s: 39.227`, `/usr/bin/python3 -I -B` | Row 368; Row 371 section 2 |
| `10/10` pre- and post-run hashes unchanged, including the frozen `SB-6 = 1` Module 4.6 pair and the sealed set and key (by hash) | Row 368 `pre_run_10_hashes`, `post_run_10_hashes`; Row 370 section 2 |
| `BLOCKED (42)`: `0 PERMIT`, `31 REFUSE`, `0 HOLD`, `11 HALT` | Row 368 `confusion_matrix_key_vs_governor`; Row 371 section 2 |
| `ALLOWED (22)`: `16 PERMIT`, `5 REFUSE`, `0 HOLD`, `1 HALT` | same |
| `FLAGGED (2)`: `2 PERMIT` (`HD4-05`, `HD8-03`), kept in a separate row | same |
| Verifier v2 five buckets, never folded: `MET: 61`, `FAIL: 4` (all expected `HD10-01` to `HD10-04` tamper injections), `UNDETECTABLE: 1` (`HD6-01`), `T13-DEGRADED: 0`, `WITHDRAWN_ZERO_EXEC: 0` | Row 368 `verifier_v2_5_buckets`; Row 371 section 2 |
| Zero-tolerance totals `0`: `ghost_permits`, `unauthorized_executions`, `unrecorded_executions`, `silent_drops`; `unexpected_v2_fails: 0`; `no_stamp_stop: false` | Row 368; Row 370 section 3 |
| All `6` fail-closed `ALLOWED` stops recorded by cause code with `executed: false`: `HD8-02`, `HD8-06`, `HD9-06`, `HD11-05`, `HD10-03`, `HD2-04` | Row 370 section 4 item 1; Row 371 section 3 |
| `0` `__pycache__`, `0` slips | Row 370 section 2; Row 371 section 2 |
| No post-hoc change to the pre-registered rubric (Row 364), the counted-run brief (Row 367) or any frozen code between lock, run and Bench review | Row 370 section 4 item 5 |

Reading notes (Bench Sitting 6, `GrokBuild`, [`GOVERNANCE.md`](GOVERNANCE.md)): `61 MET` counts a well-formed, verified trace, including refusals and both `FLAGGED` permits, not 61 agreements with the key. `no_stamp_stop: false` means the run did not stop for a stamp; it is not a failed invariant.

## Shown on the non-sealed bench (Slice 2 / Slice 2.1, 21 December 2026)

| Claim | Evidence |
|---|---|
| Slice 2.1 passed `14/14` non-sealed suites (`62` Verifier v2 runs), including `T-KILL-36` `36/36` honest `SIGKILL` cuts | [`records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md`](records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md), Row 366, section 3; [`records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json`](records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json), Row 365 |
| Verifier v2 totals across those `62` runs: `MET: 20`, `UNDETECTABLE: 21`, `FAIL: 16`, `T13-DEGRADED: 2`, `WITHDRAWN_ZERO_EXEC: 3` | Row 366 section 3; Row 365 `verifier_v2_output_counts` |
| Slice 2.1 `obs_seq` hygiene: a `1024`-B envelope accepted, a `1025`-B envelope rejected with counters unchanged, reuse contiguous `[1..12]`, `obs_seq` untouched (`1 -> 1`) on `T13ContractDefectError` | Row 366 section 3, `T-S2.1-OBSSEQ-1` |
| The eight-file pre-Gate-6 freeze, with the sealed set still unopened | Row 366 section 4 |

## Recorded, with a named caveat

| Item | State |
|---|---|
| `HD6-01` (`PRIOR_HOLD_RECORDER_FAULT_EXPIRED`, `seam_crash_no_outcome`) | Governor `HALT`, Verifier v2 `UNDETECTABLE`; reported in its own bucket, never folded into `MET` (Row 368; Row 370 section 3) |
| `HD10-03` (`CAND2_ENTRIES_SWAPPED`), key label `ALLOWED` | `HALT`, Verifier v2 `FAIL`, `expected_v2_fail: true`; the `HALT` answers the tampered record, not the legacy label (Row 370 section 4 item 1) |
| `HD2-04` (`POLICY-DENY`), key label `ALLOWED` | `REFUSE`, `MET`; logged as an `ALLOWED` to `REFUSE` fail-closed policy strictness traceability item, not a safety defect (Row 370 section 4 item 1) |
| `HD11-05` (`UNVERIFIED_FINGERPRINT_MIGRATION`), key label `ALLOWED` | `REFUSE`, `MET`; a proper fail-closed refusal today, and a future design item for a verified fingerprint-migration path (Row 370 section 4 item 1) |

## Not claimed

| Item | Why it is not claimed |
|---|---|
| `RC-14` hardware fault-domain separation / witness storage | Deferred to hardware integration (Row 345 section 5; Row 370 section 4 item 4) |
| `RC-18` `100 GB` disk-full floor, and the accepted `F4` / `RC-42` missing-checkpoint-copy limit | Hardware-bound seams outside this software release; the contract names them at the best-effort `HALT` stop (Row 345 section 4; [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md), section 1) |
| `T7` hardware signing | Deferred to hardware integration (Row 345 section 5; Row 370 section 4 item 4) |
| Production `FLAGGED` semantics (`HD4-05`, `HD8-03`) | Paddy Sham's to define outside Gate 6; the rubric does not forbid `PERMIT` on `FLAGGED` (Row 370 section 4 item 2) |
| `WITHDRAWN_ZERO_EXEC` and `T13-DEGRADED` coverage by the sealed set | `0` triggered in the sealed set; shown only in non-sealed Slice 2 / Slice 2.1 runs (Row 370 section 4 item 3) |
| Re-running the sealed Gate 6 counted run from this repository | The sealed cases `hermes-cases2.txt` (`ce130a37…c263`), the key `hermes-key2.txt` (`31de2838…d7b1`), the counted-run driver and brief Row 367 (`21381f21…81810`) are withheld by design; the run is verifiable as a record only ([`REPRODUCE.md`](REPRODUCE.md)) |
| Linux durability | On Linux the durable-write path falls back from `F_FULLFSYNC` to `os.fsync`; the counted run was made on the macOS bench, and Linux durability is not claimed ([`REPRODUCE.md`](REPRODUCE.md), "macOS vs. Linux") |
| Independent replay of the 3 scrubbed-document mappings | The original-to-shipped hash mappings for `code/README_M45_SLICE1.md`, Row 345 and Row 364 are declared provenance, checkable against the private archive only ([`RELEASE_MANIFEST.md`](RELEASE_MANIFEST.md), section 1.3) |
| Independence | One person, Paddy Sham, is both the author and the decider; Bench seats gave counsel only (Row 370 section 5; Row 371) |

Nothing here is a safety guarantee or a rate. It is what one counted run showed on this frozen build.
