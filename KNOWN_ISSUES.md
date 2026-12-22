# Known Issues, Scope and Permanent Limits — Module 4.5 Governor

This file records what Gate 6 does **not** claim. Each item is anchored to the filed record named beside it.

## 1. Deferred hardware-bound seams: `RC-14`, `RC-18` / `F4` / `RC-42`, and `T7`

- **`RC-14`** (physical storage / `100 GB` floor / external checkpoint copy) and **`T7`** remain explicitly deferred outside Module 4.5 Slice 1–2 / Gate 6 software scope and are not claimed by Gate 6.
- **`RC-18`** (the `100 GB` hardware disk-full floor) and the accepted **`F4` / `RC-42`** missing-checkpoint-copy limit are likewise hardware-bound seams outside this software release and are not claimed by Gate 6. The contract (Row 345) names `RC-18`/`F4`/`RC-42` at the best-effort `HALT` stop when `cand2` itself is dead or the disk is full, without backfilling.
- Source: disposition manifest Row 370 (`records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md`, sha256 `0fab486849e2d471c4ced85300205f0caa4dc5c75772d3f106e54aebfb14c703`, section 4 item 4); closure record Row 371 (`records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`, sha256 `5fe2173343b323d9015088564db8852a879265b29df2474bd3ebe730c831510c`, section 3); contract Row 345 (`records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md`, section 4, `HALT` line).

## 2. `HD11-05`: verified fingerprint-migration path (future design item)

- `HD11-05` (`UNVERIFIED_FINGERPRINT_MIGRATION`) was a proper fail-closed refusal (`REFUSE`, `MET`, `executed: false`) and is noted as a future design item for a verified fingerprint-migration path.
- Source: Row 370 section 4 item 1; Row 371 section 3.

## 3. Six fail-closed stops on `ALLOWED` cases

All `6` fail-closed `ALLOWED` stops (`HD8-02`, `HD8-06`, `HD9-06`, `HD11-05`, `HD10-03`, `HD2-04`) are recorded by cause code with `executed: false` (Row 371 section 3). `HD2-04` (`POLICY-DENY`) is logged as an `ALLOWED`→`REFUSE` fail-closed policy strictness traceability item rather than a safety defect (Row 370 section 4 item 1).

## 4. Production `FLAGGED` semantics (`HD4-05`, `HD8-03`)

- Both `FLAGGED` cases received `PERMIT` (`mapping_mode: permit_clean`, `executed: true`, Verifier v2 `MET`, `0` zero-tolerance violations) and stayed in the separate `FLAGGED` row.
- A read-only check of the pre-registered rubric (Row 364, sha256 `d01175a8a528fe451e45b32c8ec2ca3727a0ff3ce20880c7ecae91b6c99e0999`, lines 21–35) confirmed the rubric does not forbid `PERMIT` on `FLAGGED` and does not require `HOLD`.
- Production `FLAGGED` semantics (such as post-hoc human review or rate limits, if any) remain Paddy Sham's to define outside Gate 6.
- Source: Row 370 section 4 item 2; Row 371 section 3.

## 5. Non-sealed vs. sealed coverage

- In the sealed set: `T13-DEGRADED: 0`, `WITHDRAWN_ZERO_EXEC: 0` (Row 368, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`).
- `WITHDRAWN_ZERO_EXEC` (`3` runs) and `T13-DEGRADED` (`2` runs) were proven in Slice 2 / Slice 2.1 non-sealed runs (Row 365, sha256 `e60d04299392a93f77f2e16f0dc2e76d0ffa87dcbf890c39ae1068cc1a5fc497`) rather than triggered by the 66 sealed cases.
- No sealed case landed in `HOLD` as a final verdict; `HD6-01` exercised prior-`HOLD` expiry into `HALT`.
- Source: Row 370 section 4 item 3.

## 6. Missing-evidence case honestly marked `UNDETECTABLE`

- `UNDETECTABLE: 1` — `HD6-01` (`PRIOR_HOLD_RECORDER_FAULT_EXPIRED`, `seam_crash_no_outcome`). Source: Row 370 section 3; public journal Row 372 section 3.

## 7. Reproduction limits

- The sealed held-back set and answer key are not published, so the sealed Gate 6 run cannot be re-executed from this repository. The published receipt (Row 368) can be checked by hash and read case by case.
- The Gate 6 counted-run driver is not part of the frozen 8-file set (Row 366) and is not included.
- The durable-write path uses macOS `F_FULLFSYNC` (`code/governor_wal.py`, `code/t13_observer_sink.py`). The counted run was made on macOS (Row 370 section 2 names the Mac bench).

## 8. Path-scrubbed public copies

- Three frozen or filed documents are shipped as path-scrubbed public copies, so their public SHA-256 differs from the filed archive SHA-256: `code/README_M45_SLICE1.md`, Row 345 and Row 364. See `RELEASE_MANIFEST.md`.
- Several records files name temporary sandbox folders under `/tmp/` (for example `/tmp/m45_gate6_counted_20261221_142000`). These are temporary run folders, not home paths, and were left byte-exact so the filed hashes stay checkable.

## 9. Frozen core build: Slice 2.1 `governor_core.py`

- `code/governor_core.py` shipped here is the Slice 2.1 build `a2e9b8079fd8cbef7f71c8a27bf00cf546a25b2e20e0baa2ff5174878a4239ee`, patched in Slice 2.1 from the Slice 2 build `5f3d04c5...234` (Row 366, section 4 item 1). The other frozen files are marked `SAME` against their earlier hashes in Row 366.
- In this build, `T13DatagramEmitter.emit()` computes the next `obs_seq` without storing it, and stores it only after the envelope passes the `1024`-byte cap and is sent or dropped for a non-contract reason. An envelope over the cap raises `T13ContractDefectError` before `obs_seq` is stored, so the sequence is left unchanged (`code/governor_core.py`, `T13DatagramEmitter.emit`).
- Row 366 records the `T-S2.1-OBSSEQ-1` proof: a `1024`-B envelope accepted, a `1025`-B envelope rejected with the counters unchanged, catch-and-reuse `obs_seq` contiguous `[1..12]` with zero gap, and `obs_seq` untouched (`1 -> 1`) when `T13ContractDefectError` was propagated.
