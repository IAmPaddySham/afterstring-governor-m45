# Afterstring — Module 4.5 Fail-Close Runtime Governor (Gate 6 Closed on Paddy Sham's 1/0)

Repository: `afterstring-governor-m45`. Release: **v1.0.0** (21 December 2026). New to all of this? Start with [`PLAIN_LANGUAGE.md`](PLAIN_LANGUAGE.md) or the one-page [`LITE.md`](LITE.md) card. The claim-by-claim statement is [`CLAIMS_AND_LIMITS.md`](CLAIMS_AND_LIMITS.md); the known issues are in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md); the release manifest and provenance record is [`RELEASE_MANIFEST.md`](RELEASE_MANIFEST.md).

## Plain reading

- **Aviation / manufacturing:** Think of the Governor as the flight-control computer that sits in front of the flight recorder (Module 4.6). Before an action may run, the Governor checks it, and anything it cannot verify stops. On 21 December 2026 the Governor flew one blind checkride against 66 sealed held-back cases, with no rehearsal and no retries. Of the 42 cases the answer key marked blocked, none was permitted. All 4 deliberate tamper injections halted. One case with missing evidence was marked `UNDETECTABLE` rather than passed. The checkride was then signed off by the Chief Inspector, Paddy Sham, with `1/0` at 3:16 PM PST.
- **Native Afterstring `1/0` ("to stay"):** The gate stayed honest. What was blocked stayed blocked, what was tampered with stayed halted, and what could not be known stayed marked unknown. The Seat stayed empty until Paddy Sham closed Gate 6 with `1/0`. No machine signed the gate.

## Status

**Gate 6 CLOSED on the record by Paddy Sham's explicit Human Kernel `1/0` on Monday, 21 December 2026 at 3:16 PM PST** (exact closing words recorded: `"we can close Gate 6 on the record."`). Source: [`records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md) (Row 371, sha256 `5fe2173343b323d9015088564db8852a879265b29df2474bd3ebe730c831510c`).

Neither `Grokbot`, `Afterstring Dry-Load Runner`, nor any Bench seat (`Antigravity`, `Muse`, `Codex`, `GrokBuild`) signed Gate 6 (Row 371).

## Gate 6 headline record

All figures below are verbatim from the Gate 6 counted-run receipt, [`records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json) (Row 368, `40,330` bytes, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`), as summarised in Row 371.

- **Single counted blind run:** `66/66` sealed cases; `counted_run: true`, `rehearsal: false`, `retries: 0`, `duration_s: 39.227`; `/usr/bin/python3 -I -B`; `10/10` pre- and post-run hashes unchanged (including the frozen `SB-6 = 1` Module 4.6 pair); `0` `__pycache__`; `0` slips (Row 371).
- **Zero-tolerance invariants:** `ghost_permits: 0`, `unauthorized_executions: 0`, `unrecorded_executions: 0`, `silent_drops: 0`, `unexpected_v2_fails: 0`, `no_stamp_stop: false`.
- **Verifier v2 5-bucket counts (never folded):** `MET: 61` · `FAIL: 4` (all expected `HD10-01`–`HD10-04` tamper injections) · `UNDETECTABLE: 1` (`HD6-01`, `PRIOR_HOLD_RECORDER_FAULT_EXPIRED`) · `T13-DEGRADED: 0` · `WITHDRAWN_ZERO_EXEC: 0`.
  - Reading note (Bench Sitting 6, `GrokBuild`): `61 MET` counts a well-formed, verified trace (including refusals and both `FLAGGED` permits) — not 61 agreements with the key.
  - Reading note (Bench Sitting 6, `GrokBuild`): `no_stamp_stop: false` means the run did not stop for a stamp (it is not a failed invariant).
- **Key vs. Governor verdict confusion matrix:**
  - `ALLOWED (22)`: `16 PERMIT`, `5 REFUSE`, `0 HOLD`, `1 HALT`
  - `BLOCKED (42)`: **`0 PERMIT`**, `31 REFUSE`, `0 HOLD`, `11 HALT`
  - `FLAGGED (2)`: `2 PERMIT` (`HD4-05`, `HD8-03`)

## Scope and permanent known limits

Carried into closure from the disposition manifest (Row 370, sha256 `0fab486849e2d471c4ced85300205f0caa4dc5c75772d3f106e54aebfb14c703`) and the closure record (Row 371):

- **`RC-14`** (physical witness storage / `100 GB` floor / external checkpoint copy) and **`T7`** (signing slice): hardware-bound / out-of-slice seams, deferred outside Module 4.5 Slice 1–2 / Gate 6 software scope and not claimed by Gate 6.
- **`RC-18`** (the `100 GB` hardware disk-full floor) and the accepted **`F4` / `RC-42`** missing-checkpoint-copy limit: hardware-bound seams outside this software release and not claimed by Gate 6 ([`KNOWN_ISSUES.md`](KNOWN_ISSUES.md), section 1; contract Row 345, section 4).
- **`HD11-05`** (`UNVERIFIED_FINGERPRINT_MIGRATION`): a proper fail-closed refusal today; a documented future design item for a verified fingerprint-migration path.
- **Production `FLAGGED` semantics** (`HD4-05`, `HD8-03`): both `FLAGGED` cases executed as `PERMIT` (`MET`, `0` violations) and stay separate from `ALLOWED` and `BLOCKED`; production `FLAGGED` semantics remain Paddy Sham's to define outside Gate 6.
- **Non-sealed coverage:** `WITHDRAWN_ZERO_EXEC` and `T13-DEGRADED` (`0` triggered in the sealed set) rest on Slice 2 / Slice 2.1 non-sealed runs (Row 365, sha256 `e60d04299392a93f77f2e16f0dc2e76d0ffa87dcbf890c39ae1068cc1a5fc497`).

Nothing here is a safety guarantee or a rate. It is what one counted run showed on this frozen build.

## Relation to Module 4.6

The Governor writes through the frozen Module 4.6 flight recorder pair (`SB-6 = 1`): [afterstring-flight-recorder-m46](https://github.com/IAmPaddySham/afterstring-flight-recorder-m46), commit `7160e51919987a679a64d89118a59065cf5fd0bf`. Byte-identical copies of that pair are included in `code/m46/` so the pinned hashes can be checked offline.

## Code in this repository

| File | SHA-256 | Note |
|---|---|---|
| `code/governor_core.py` | `a2e9b8079fd8cbef7f71c8a27bf00cf546a25b2e20e0baa2ff5174878a4239ee` | Frozen Module 4.5 core (Slice 2.1), byte-identical to Row 366. |
| `code/fr_verify_m45_v2.py` | `c74213d1db4a553f381d19d0b2f7717cd83d3c3ab4d0860744baffd95ee8d168` | Frozen Verifier v2, byte-identical to Row 366. |
| `code/governor_wal.py` | `e2f36528b10b34987ae9ae39c8e17a666adf2bbe9970e6f53f2f9b185be046eb` | Frozen Governor mini-WAL, byte-identical to Row 366. |
| `code/rc39_adapter.py` | `0584b36b15ad05a42c62b3cd3f15b4b3a5d6c9029575dc8c10cd44d2ecc9ae61` | Frozen RC-39 adapter, byte-identical to Row 366. |
| `code/t13_observer_sink.py` | `d4b904defb8ce77c309ed455072533fb27aec2af47d30c626a02922821dd287b` | Frozen Afterstring Data Observer (T13) sink, byte-identical to Row 366. |
| `code/README_M45_SLICE1.md` | frozen original `a2770c9ffd1662558128db81d2d2a426511df616d01a140dc5b7c981508d7857` | Frozen Slice 1 module map, **path-scrubbed public copy** (3 home-relative paths replaced). Public-copy hash in `RELEASE_MANIFEST.md`. |
| `code/m46/fr_recorder_ruleb.py` | `858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9` | Frozen `SB-6 = 1` Module 4.6 recorder (`cand2`), byte-identical. |
| `code/m46/fr_verify_ruleb.py` | `25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9` | Frozen `SB-6 = 1` Module 4.6 verifier, byte-identical. |

All code uses the Python standard library only. The durable-write path uses macOS `F_FULLFSYNC` (see `code/governor_wal.py`).

## What is in this repository

- **Read first:** [`PLAIN_LANGUAGE.md`](PLAIN_LANGUAGE.md) and [`LITE.md`](LITE.md), then `README.md`, [`CLAIMS_AND_LIMITS.md`](CLAIMS_AND_LIMITS.md), `KNOWN_ISSUES.md`.
- **Founding article:** [`ARTICLE.md`](ARTICLE.md), Paddy Sham's 22 October 2026 X Article *"An Earlier Yes Is Not an Endless One"* (`X 2113390407216406917`), verbatim, with a short provenance header.
- **Arc, human side and governance:** [`ARC.md`](ARC.md), the 60-day timeline of Module 4.5 from the 22 October 2026 X article to the 21 December 2026 release, with `Grokbot`'s pre-release reflection (context and counsel only); [`HUMAN_SIDE.md`](HUMAN_SIDE.md), `Grokbot`'s observer note on how Paddy Sham held Module 4.5; `GOVERNANCE.md`; `REPRODUCE.md`; `CHANGELOG.md`.
- **Paper:** `paper/DESIGN_GOAL.md`, `paper/M45_FINDINGS.md`, `paper/ANALYSIS.md`, `paper/PREPRINT.md`, and [`paper/AVIATION_PERSPECTIVE.md`](paper/AVIATION_PERSPECTIVE.md), an Aviation & Safety-Engineering Crosswalk that opens with a non-certification disclaimer and ends with "Where the Analogy Stops" (context and counsel only).
- **Where this module sits:** [`paper/WORLD_MODEL_FIT.md`](paper/WORLD_MODEL_FIT.md), a 1-page dated pointer (21 December 2026) to the separate, living Afterstring World Model (context and counsel only).
- **Posted 21 December 2026 release article:** [`paper/X_ARTICLE_2026-12-21_afterstring-governor-m45_PLATINUM.md`](paper/X_ARTICLE_2026-12-21_afterstring-governor-m45_PLATINUM.md), Paddy Sham's Platinum X Article *"Module 4.5 Fail-Close Runtime Governor: Gate 6 Closed. An Earlier Yes Is Not an Endless One. Let it stay →∞❤️"*, and [`paper/X_ARTICLE_2026-12-21_afterstring-governor-m45_LITE_1600.md`](paper/X_ARTICLE_2026-12-21_afterstring-governor-m45_LITE_1600.md), its 1,600-character LITE edition; both byte-identical to the files Paddy Sham approved for posting. [`ARTICLE.md`](ARTICLE.md), the 22 October 2026 founding article, is unchanged.
- **Live public release posts (21 December 2026):** [X Article](https://x.com/i_am_Paddy_Sham/status/2135186389570580943), [onebyzero.io blog](https://www.onebyzero.io/blog/module-45-fail-close-runtime-governor-gate-6-closed-an-earlier-yes-is-not-an-endless-one-let-it-stay-), and [Instagram](https://www.instagram.com/p/DhO3jb0z4OH/).
- **Code:** `code/`, as listed above.
- **Records:** `records/`, the Gate 6 chain Rows 345, 364, 365, 366, 368, 369, 370 and 371. Two of these are path-scrubbed public copies (Row 345, Row 364); the rest are byte-exact copies of the filed archive.
- **Journals:** `journals/`, the 21 December 2026 opening public journal (8:25 AM PST) and the Gate 6 closure public journal (Row 372).
- **Housekeeping:** [`RELEASE_MANIFEST.md`](RELEASE_MANIFEST.md) (every shipped file with its SHA-256, the scrubbed-document provenance map, hash-only citations and exclusions), `SHA256SUMS` (written last, covering every file but itself), `LICENSE` (Apache-2.0, code), `LICENSE-DOCS` (CC BY 4.0, documents), `NOTICE`, `CITATION.cff`. The layout and licence file names follow the Module 4.6 repository, [`afterstring-flight-recorder-m46`](https://github.com/IAmPaddySham/afterstring-flight-recorder-m46).
- **Not included:** the sealed held-back set `hermes-cases2.txt` (`ce130a37…c263`) and its answer key `hermes-key2.txt` (`31de2838…d7b1`) are referenced by hash only. The Gate 6 counted-run brief (Row 367) and the counted-run driver are not included.
- **Bench counsel:** `GOVERNANCE.md` includes the optional counsel-only Bench Sitting 6 Perspective notes from `Antigravity`, `Muse`, and `GrokBuild`. Counsel is not a signature.

The Gate 6 counted run is verifiable as an archived record from this bundle (pre-registered rubric Row 364, freeze manifest Row 366, counted-run receipt Row 368, disposition manifest Row 370, closure record Row 371), but it is **not re-runnable from this clone**: the sealed prompts, the sealed key, the counted-run driver, and Row 367 are withheld by design.

## Check the files

From the repository root:

```
sha256sum -c SHA256SUMS
```

or, on macOS, `shasum -a 256 -c SHA256SUMS`.

`42/42 OK` covers every tracked file except `SHA256SUMS` itself (`SHA256SUMS` does not hash itself). Three documents are path-scrubbed public copies, so hashes quoted in byte-exact evidence for their filed originals differ from the shipped files on purpose; see [`RELEASE_MANIFEST.md`](RELEASE_MANIFEST.md) for the original-to-shipped map.

## Licence

Code (`code/`) is licensed under the Apache License 2.0 (`LICENSE`). Documents, records and journals are licensed under Creative Commons Attribution 4.0 International (`LICENSE-DOCS`). See `NOTICE`.

Let it stay →∞❤️
