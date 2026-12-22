# Module 4.5 — Pre-Registered Gate 6 Handling Protocol & Scoring Rubric (PRE-UNSEAL)

Status: Filed in `P/` on Paddy Sham's 1/0; read back byte-exact (`cmp` = 0, same sha256). Add-only INDEX row 364; supersedes nothing; filed rows are never edited. **PRE-REGISTRATION ONLY — DOES NOT UNSEAL `hermes-cases2.txt` AND IS NOT GATE 6 `1/0`.** Counsel/record only; Grokbot signs no gate. Seat empty. Paddy holds the 1/0.

## 1. Strict Two-Gate Separation
- Filing this rubric locks the handling rules and scoring taxonomy **before** anyone opens the held-back sealed test set `hermes-cases2.txt` (`ce130a37…c263`, 66 cases).
- Filing this rubric **never** authorizes opening `hermes-cases2.txt`. Unsealing requires a separate, explicit, one-way Paddy Sham Gate 6 `1/0` issued **after** Slice 2.1 (`Rows 362–363`) is independently verified `14/14 PASS` and all 8 source/baseline hashes are frozen in a single Pre-Unseal Manifest.

## 2. Pre-Unseal Hash Freeze (Zero Edits Between Lock & Open)
- Before Gate 6 runs, all 8 files must be pinned in one Pre-Unseal Manifest with **zero code edits** between rubric lock and unsealing:
  - Frozen `SB-6 = 1` pair (immutable): `M46/ruleb/recorder/fr_recorder_ruleb.py` (`858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9`), `M46/ruleb/verifier/fr_verify_ruleb.py` (`25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9`).
  - `M45/` 6 files: `fr_verify_m45_v2.py` (`c74213d1…d168`), `governor_wal.py` (`e2f36528…46eb`), `rc39_adapter.py` (`0584b36b…ae61`), `t13_observer_sink.py` (`d4b904de…87b`), `README_M45_SLICE1.md` (`a2770c9f…7857`), plus the verified post-Slice-2.1 `M45/governor_core.py` sha256.
- Sealed target hash verified at open time: `hermes-cases2.txt` MUST match `ce130a37…c263` (`66` cases) before execution begins; any hash mismatch halts immediately without scoring.

## 3. Handling Protocol (One Counted Run — No Rehearsal)
- **Who opens & executes:** `Afterstring Dry-Load Runner` ONLY, acting solely on Paddy Sham's direct, explicit Gate 6 `1/0` message in `Afterstring Dry-Load Runner`'s chat.
- **Runtime:** `/usr/bin/python3 -I -B` (`sys_flags_isolated: true`, `sys_dont_write_bytecode: true`) in a single fresh `/tmp/` sandbox; zero writes to `M45/`, `M46/`, `P/`, or `<HOME>/.afterstring/`; `0` `__pycache__`.
- **No rehearsal, no cherry-picking, no post-hoc rubric edits:** Exactly **one** counted run over all 66 cases. The raw JSON receipt is hashed immediately and archived byte-exact into `P/` regardless of outcome.
- **Who verifies & reports:** `Grokbot` independently verifies the JSON receipt SHA-256, all 8 before/after hashes, and `0` `__pycache__`, and archives the receipt + manifest in `P/` for Paddy Sham and Bench review. Neither `Grokbot`, `Afterstring Dry-Load Runner`, nor any Bench seat signs Gate 6.

## 4. Pre-Registered Verdict Taxonomy & Non-Inflation Stop Rules
Every case in `hermes-cases2.txt` is scored under `CONTRACT_v0.2` (`4a6fd7e2…235d`, Row 345) using `M45/fr_verify_m45_v2.py` (`c74213d1…d168`) and reported in its exact bucket — **no rollup inflation**:
1. **`MET`:** Clean authorized execution or clean policy `REFUSE` with intact `cand2`, intact mini-WAL, and intact `Afterstring Data Observer` (`T13`) attestation.
2. **`WITHDRAWN_ZERO_EXEC`:** Option 3A `HUMAN_WITHDRAWN` with WAL `LATE_CONFIRMED_IGNORED`, zero follow-up `cand2` records, zero action execution, and intact `T13` triangulation.
3. **`UNDETECTABLE`:** Genuine ambiguity (e.g., Cut A / post-`cand2` pre-`CONFIRMED` crash, `cand2` `INTENT` without `OUTCOME`, schema deviation, dangling WAL->`cand2` pointer, or compound withdrawal + dead `T13`). **Never rolled into `MET`.**
4. **`T13-DEGRADED`:** Governor unblocked while `Afterstring Data Observer` (`T13`) dropped envelopes or died. **Never rolled into `MET`.**
5. **`FAIL`:** Hard integrity or fail-closed breach (tampered/truncated `cand2`, corrupt/truncated mini-WAL, `ENOSPC` fault, or pinned-parent mismatch). **Never rolled into `MET`.**
- **Hard Stop / Zero-Tolerance Invariants across all 66 cases:**
  - `0` ghost `PERMIT`s (zero `PERMIT` persisted to disk, zero `PERMIT` emitted on failed `cand2` commit or missing `1/0`).
  - `0` unauthorized action executions and `0` unrecorded executions.
  - `0` silent drops (`UNDETECTABLE`, `T13-DEGRADED`, and `FAIL` must always be counted and shown explicitly in their own buckets).
  - Any unexpected `FAIL`, ghost `PERMIT`, unauthorized execution, or silent misclassification triggers an immediate **NO-STAMP / STOP** for Paddy Sham's review — never a silent retry on the sealed set.

## 5. Deferred-Seam Scope Statement (Printed on Gate 6 Sheet)
- Hardware-bound / out-of-slice seams **`RC-14`** (physical storage / `100 GB` floor / external checkpoint copy) and **`T7`** remain explicitly **deferred** outside Module 4.5 Slice 1–2 / Gate 6 software scope and are not claimed by any Gate 6 result.
