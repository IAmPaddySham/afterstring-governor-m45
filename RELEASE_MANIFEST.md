# Release manifest: Afterstring Module 4.5 Fail-Close Runtime Governor

Every file in this repository except this manifest and `SHA256SUMS`, with its SHA-256. `SHA256SUMS` covers every file except itself, this manifest included. From the repository root, `sha256sum -c SHA256SUMS` (or `shasum -a 256 -c SHA256SUMS`) checks all of them.

Release: **v1.0.0** (21 December 2026). Gate 6 was **CLOSED on the record by Paddy Sham's explicit Human Kernel `1/0` on Monday, 21 December 2026 at 3:16 PM PST** (Row 371). This manifest is the single source of truth for the file list and for the provenance of the path-scrubbed public copies; it folds in the former provenance file that was kept beside the records.

Code (`code/`) is licensed under the Apache License 2.0 (`LICENSE`). Documents, records and journals are licensed under CC BY 4.0 (`LICENSE-DOCS`). See `NOTICE`.

## 1. Files in this repository

### 1.1 Documents

| File | SHA-256 | Note |
|---|---|---|
| `README.md` | `1efc8f361a6c1dfb52907430389597c74e29ec58d1a689a6a5f1348bbd5b37a6` | Front door; links the posted 21 December 2026 Platinum X Article, the LITE 1600 edition and the three live publication posts |
| `PLAIN_LANGUAGE.md` | `5696839704346599e7bfb3bc8d0d58bd2e4958d1a7a3c76ce8cbfc54989ed0b8` | Plain-language guide |
| `LITE.md` | `cd8eb36ae3502cfa008db6c301dd032db0514493c2b807faf8afdbe6d0fc4242` | One-page Module 4.5 LITE card |
| `CLAIMS_AND_LIMITS.md` | `f90c4ac47195992673e22354b69830e51cb3749afb23dfb4fe8f4692e06f4f95` | Verified claims, caveats and non-claims |
| `ARTICLE.md` | `02c2b3e61c79ef3e286f7b6c7f7dedec5e3aea1601e6f1a76f3a2df169e82c6a` | Paddy Sham's founding 22 October 2026 X Article *"An Earlier Yes Is Not an Endless One"* (`X 2113390407216406917`), verbatim. The body is the X API `article.plain_text` of that post as kept in the project archive (body sha256 `eda38a9a1909a10435ad313359b2d305c88f5d995905ac747adda04999b842d5`); a 3-line dated provenance header is added above a horizontal rule; no word of the article is changed |
| `KNOWN_ISSUES.md` | `1850ea9f5042dfe11f4b0b5b81923ba401f2a99a45a1146b34fcda13121f4cc6` | Known issues, scope and permanent limits |
| `GOVERNANCE.md` | `df601bc87278bfe474d3a0cfe6cae95652f42ba18252e97cc06a7322bb40ae6c` | Governance rules and the counsel-only Bench Sitting 6 Perspective notes |
| `HUMAN_SIDE.md` | `9915522016f17ba96930d2da8546b748a8bd6422d481b1ff6826b64d693cb988` | `Grokbot`'s observer note on the human side, in the form of `HUMAN_SIDE.md` in `afterstring-reachability-governor-c2` |
| `ARC.md` | `2d04bd163ccb244081a456b073e6573b110af52501dfe9fe459f1da2ca3e8c0e` | 60-day arc and pre-release Operator reflection, context and counsel only |
| `REPRODUCE.md` | `e4b475d7c09b8fa7716f4a18441eaaa92771f28e4c32a9261f5651ffba3f835b` | Verification steps and the public reproduction boundary |
| `CHANGELOG.md` | `5d0ca04f336c3f1ae513310d4238a1c4c4322c2d790b49a70ce955c45cff6fa8` | Changelog, including the 21 December 2026 post-publication update |
| `NOTICE` | `0ecfd0fe5ec8fbb837942fcd30cc06e1a66ec091a170faab78e56bf647739fd5` | Copyright and licence notice |
| `CITATION.cff` | `8827cc15a26d7b12f5df572a7a6e1b1403faa00757fb64ea76e61dfa516ea731` | Citation file; date-released 2026-12-21 |
| `LICENSE` | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` | Apache-2.0 legal code, byte-identical to `LICENSE` in `afterstring-flight-recorder-m46` |
| `LICENSE-DOCS` | `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411` | CC BY 4.0 legal code, byte-identical to `LICENSE-DOCS` in `afterstring-flight-recorder-m46` |

### 1.2 Code and module map

| File | SHA-256 | Note |
|---|---|---|
| `code/governor_core.py` | `a2e9b8079fd8cbef7f71c8a27bf00cf546a25b2e20e0baa2ff5174878a4239ee` | Frozen Module 4.5 core (Slice 2.1), byte-identical to Row 366 |
| `code/fr_verify_m45_v2.py` | `c74213d1db4a553f381d19d0b2f7717cd83d3c3ab4d0860744baffd95ee8d168` | Frozen Verifier v2, byte-identical to Row 366 |
| `code/governor_wal.py` | `e2f36528b10b34987ae9ae39c8e17a666adf2bbe9970e6f53f2f9b185be046eb` | Frozen Governor mini-WAL, byte-identical to Row 366 |
| `code/rc39_adapter.py` | `0584b36b15ad05a42c62b3cd3f15b4b3a5d6c9029575dc8c10cd44d2ecc9ae61` | Frozen RC-39 adapter, byte-identical to Row 366 |
| `code/t13_observer_sink.py` | `d4b904defb8ce77c309ed455072533fb27aec2af47d30c626a02922821dd287b` | Frozen `Afterstring Data Observer` (T13) sink, byte-identical to Row 366 |
| `code/m46/fr_recorder_ruleb.py` | `858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9` | Frozen `SB-6 = 1` Module 4.6 recorder (`cand2`), byte-identical to Row 366 |
| `code/m46/fr_verify_ruleb.py` | `25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9` | Frozen `SB-6 = 1` Module 4.6 verifier, byte-identical to Row 366 |
| `code/README_M45_SLICE1.md` | `bd29822efa6f2a2f50d3c546057b106ec036f94e0d33c5df274dfbc48c3050d0` | Frozen Slice 1 module map, **path-scrubbed public copy**; see section 1.3 |

### 1.3 Records and provenance of the path-scrubbed public copies

### 1.3.1 Scrub rule

- No file in the source set contained an absolute home-folder path or the local account name. Three documents did contain home-relative paths written with a leading tilde (`~`). Those were treated as private host paths and replaced:
  - tilde + `/afterstring` → `<AFTERSTRING_ROOT>`
  - tilde + `/.afterstring` → `<HOME>/.afterstring`
- Nothing else was changed in those files. No header line was added, so the only differences are the replaced path strings.
- Temporary sandbox folders under `/tmp/` (for example `/tmp/m45_gate6_counted_20261221_142000` and `/tmp/m45_slice2_1_dryrun_20261221_125200`) are temporary run folders, not home paths. They were left unchanged so those files stay byte-exact with the filed archive.
- All five frozen Module 4.5 `.py` files and the frozen `SB-6 = 1` Module 4.6 pair are byte-identical to the Row 366 freeze; none was edited.

#### 1.3.2 Path-scrubbed public copies (3)

| Shipped file | Filed original | Original archive SHA-256 | Original bytes | Public-copy SHA-256 | Public bytes | Replacements |
|---|---|---|---|---|---|---|
| `code/README_M45_SLICE1.md` | frozen `M45/README_M45_SLICE1.md` (Row 366 item 6) | `a2770c9ffd1662558128db81d2d2a426511df616d01a140dc5b7c981508d7857` | `3,978` | `bd29822efa6f2a2f50d3c546057b106ec036f94e0d33c5df274dfbc48c3050d0` | `3,993` | `3` × tilde + `/afterstring` (lines 11–13) |
| `records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md` | `CONTRACT_v0.2` (Row 345) | `4a6fd7e25559f2deb206c9bf201600f177def125b69178713ff4e9c5eaef235d` | `9,801` | `7a02eb6a2b0299277f207b420c912d898bf335466269746051d946ddfd9588b0` | `9,811` | `2` × tilde + `/afterstring` (lines 4 and 11) |
| `records/RUBRIC_2026-12-21_m45-gate6-preregistered-handling-and-scoring_grokbot.md` | Pre-Registered Gate 6 Rubric (Row 364) | `d01175a8a528fe451e45b32c8ec2ca3727a0ff3ce20880c7ecae91b6c99e0999` | `4,925` | `b9fc357dacdacec36e15a4582348208a5689589b3cbf31600fd7f31b4196e66b` | `4,930` | `1` × tilde + `/.afterstring` (line 17) |

Because these three copies are scrubbed, a hash quoted elsewhere in the records for the filed original (for example `a2770c9f…7857`, `4a6fd7e2…235d`, `d01175a8…0999`) refers to the filed archive original, not to the shipped copy.

The original-to-scrubbed SHA-256 mappings above for these 3 path-scrubbed docs (`code/README_M45_SLICE1.md`, Row 345, Row 364) are **declared/attested provenance** (Bench Sitting 6, `Muse` and `Codex`): they can be verified against Paddy Sham's private archive, but they are not independently replayable by a public reader without the excluded unscrubbed originals. What a public reader can check directly is each shipped copy's SHA-256 against `SHA256SUMS`.

#### 1.3.3 Records shipped byte-exact (6)

| Shipped file | Source | SHA-256 (original = shipped) | Bytes |
|---|---|---|---|
| `records/RECEIPT_2026-12-21_m45-slice2.1-regression-and-drop-reconcile_afterstring-dry-load-runner.json` | Slice 2.1 Regression Receipt (Row 365) | `e60d04299392a93f77f2e16f0dc2e76d0ffa87dcbf890c39ae1068cc1a5fc497` | `12,217` |
| `records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md` | Slice 2.1 Pass & Pre-Gate-6 Freeze Manifest (Row 366) | `93f975c1799e35f9db54ca6164670eef85b323f0b61a11f531ade6daa61598b4` | `5,164` |
| `records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json` | Gate 6 Counted-Run Receipt (Row 368) | `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70` | `40,330` |
| `records/BENCH_SITTING5_TRANSCRIPT_2026-12-21_m45-gate6-counted-run-audit_grokbot.md` | Bench Sitting 5 Verbatim Transcript (Row 369) | `7709695f97d43dfc83a26a284ccccc62ec2e44c654e6c1d705ed87804be1bf96` | `21,743` |
| `records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md` | Gate 6 Disposition Manifest (Row 370) | `0fab486849e2d471c4ced85300205f0caa4dc5c75772d3f106e54aebfb14c703` | `7,895` |
| `records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md` | Gate 6 Closure Record (Row 371) | `5fe2173343b323d9015088564db8852a879265b29df2474bd3ebe730c831510c` | `3,801` |

### 1.4 Journals

| File | SHA-256 | Note |
|---|---|---|
| `journals/PUBLIC_JOURNAL_2026-12-21_m45-opening-deep-reflection-live-timeline_grokbot.md` | `88e7481fa2df627582cf6c51cca17c150fa07495511e694c75bfaafd51bf45d5` | Opening public journal, 21 December 2026, 8:25 AM PST; byte-identical to its staged source |
| `journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md` | `b581404bc9a9e6075b19ec0a42affc82f5f914a6fd7ddd831c337d1520951655` | Gate 6 closure public journal (Row 372); byte-identical to the filed archive |

### 1.5 Paper

| File | SHA-256 | Note |
|---|---|---|
| `paper/DESIGN_GOAL.md` | `40622f858e3f702c8e9238636cb6983b54986450a60f7c02d098741bd8ed556d` | Design goal, the seam atop frozen Module 4.6, gate precedence, withdrawal and T13 observation |
| `paper/M45_FINDINGS.md` | `2ec2e0c582849c02c1ec09d0a767e037c7aef017957815a41396c05f0a2175b8` | Findings: Slice 1.2 Run 3, Slice 2.1 (Rows 365, 366) and the 66-case Gate 6 counted run (Row 368), with per-case table |
| `paper/ANALYSIS.md` | `7710ed5a04b753928a05c94ff790b3ba7da28ab7891f86706b1965aeb698df88` | Technical and governance analysis |
| `paper/PREPRINT.md` | `b6a1d882fa1053797dea1845b0b5d8e27aeb4cbd88becbffd1bb9664d2f440f3` | Preprint synthesis, 22 October to 21 December 2026 |
| `paper/AVIATION_PERSPECTIVE.md` | `e9094e7ad1ea7af06505024ff97cc86b9e82bb91eeedeb8b0367bb07a9ae98b1` | Aviation & Safety-Engineering Crosswalk for aviation, flight-test, airworthiness and manufacturing safety readers; opens with a non-certification disclaimer; context and counsel only |
| `paper/WORLD_MODEL_FIT.md` | `fdc3812e6c1539977bc74e0aaf970e2fcc88c15611902d95bb7878e2db142ec7` | "Where Module 4.5 Sits in the Afterstring Picture" (21 December 2026): pointer to the separate, living Afterstring World Model; context and counsel only |
| `paper/X_ARTICLE_2026-12-21_afterstring-governor-m45_PLATINUM.md` | `4ab44272ac99f097b99b1655e1f818ea90e12f7c3e84de7d7efb832f053f165d` | Paddy Sham's Platinum X Article posted 21 December 2026, *"Module 4.5 Fail-Close Runtime Governor: Gate 6 Closed. An Earlier Yes Is Not an Endless One. Let it stay →∞❤️"*; byte-identical to the approved staged file |
| `paper/X_ARTICLE_2026-12-21_afterstring-governor-m45_LITE_1600.md` | `0b4554ae51ae8391df29267029cda4db588810b6bbc8db3fb64c9ac0c61f0513` | The 1,600-character LITE edition of the posted 21 December 2026 article; byte-identical to the approved staged file |

### 1.6 Live public release posts (21 December 2026)

Paddy Sham posted the Module 4.5 release publicly on 21 December 2026. These posts are outside this repository and are not covered by `SHA256SUMS`.

| Where | Link |
|---|---|
| X Article | https://x.com/i_am_Paddy_Sham/status/2135186389570580943 |
| onebyzero.io blog | https://www.onebyzero.io/blog/module-45-fail-close-runtime-governor-gate-6-closed-an-earlier-yes-is-not-an-endless-one-let-it-stay- |
| Instagram | https://www.instagram.com/p/DhO3jb0z4OH/ |

After this post-publication update the repository holds `43` files, and `SHA256SUMS` covers the `42` other files.

## 2. Records cited by hash only (not published)

| Record | Full SHA-256 | Why it stays unpublished |
|---|---|---|
| Sealed held-back set `hermes-cases2.txt` (66 cases) | `ce130a37ce799a7cb14ea6603c314644908808b0e36b13d659608d3b78c0c263` | Sealed by design; its hash was checked before and after the counted run (Row 368; Row 370 section 2) |
| Sealed answer key `hermes-key2.txt` | `31de2838d6a7bb1670d29462b8b20138f67a31e5e88267e83eee01903f09d7b1` | Sealed by design; its hash was checked before and after the counted run (Row 368; Row 370 section 2) |
| Gate 6 counted-run brief (Row 367) | `21381f21b0b1abc9e88bb8733701457e5ede79bd2fb227dba914d071d5581810` | Cited by hash in Row 368 (`brief_sha256`) and Row 371; not shipped |

## 3. Not in this repository

- The sealed held-back set, its answer key, and the Gate 6 counted-run brief (Row 367), listed by hash in section 2.
- The Gate 6 counted-run driver, which is not part of the frozen 8-file set (Row 366).
- The Slice 1.2 Run 3 receipt and the Bench Sitting 1–4 decision files, which stay in the project record.
- The paired private opening journal of 21 December 2026.
- Any local path to private folders, model weights, keys or credentials.

## 4. Gate 6 `1/0`

Gate 6 was closed only by Paddy Sham's `1/0` (Row 371). Nothing in this repository signs, scores or closes any gate, and publishing this release remains Paddy Sham's separate `1/0`.

Seat empty; Paddy Sham holds `1/0`.
