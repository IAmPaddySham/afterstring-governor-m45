# Plain language: the Module 4.5 Fail-Close Runtime Governor

New to all of this? This page is the short version; the one-page card is [`LITE.md`](LITE.md). The claim-by-claim statement is [`CLAIMS_AND_LIMITS.md`](CLAIMS_AND_LIMITS.md). The founding article is [`ARTICLE.md`](ARTICLE.md), and the 60-day timeline is [`ARC.md`](ARC.md).

## Where it started

On 22 October 2026, Paddy Sham published Module 4.5 on X as the article *"An Earlier Yes Is Not an Endless One"* (`X 2113390407216406917`, <https://x.com/i_am_Paddy_Sham/status/2113390407216406917>, reproduced verbatim in [`ARTICLE.md`](ARTICLE.md)). Its core line is: "A yes is given by a person, for one action, at one moment. It is not a key left under the mat. An earlier yes is not an endless one." On 21 December 2026 that sentence had become code, a counted run, and a human closure ([`records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md), Row 371).

## What Module 4.5 is

**Aviation / manufacturing plain reading.** Module 4.6 is the flight recorder, the black box that writes down what happened. Module 4.5 is the flight-control computer in front of it: before an action may run, the Governor checks that a fresh human `1/0` covers this exact action and that the recorder has durably saved the decision. Anything it cannot verify stops. On a factory line, it is the interlock in front of the press: the press does not cycle on an old clearance, and the batch record is written before the part moves. (Module map: [`code/README_M45_SLICE1.md`](code/README_M45_SLICE1.md); contract: [`records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md`](records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md), Row 345.)

**Native Afterstring `1/0` ("to stay") plain reading.** The gate stays honest by refusing to treat an earlier yes as a standing one. A `PERMIT` is never written to disk and never reused (Row 345, section 1). If the human withdraws `1/0` while the recorder is still saving, the request is closed with zero execution, and a late confirmation is recorded as ignored (Row 345, section 4). The Seat stayed empty until Paddy Sham closed Gate 6 with `1/0` (Row 371).

## The four answers the gate can give

The Governor answers with one of four technical codes (Row 345, section 1):

- **`PERMIT`**: a single-action proceed grant, given only after every precondition passes and the recorder has confirmed the save. It is never stored and never reused.
- **`REFUSE`**: a clean, non-fault stop of one attempt, for example a missing human `1/0` or a policy denial. Nothing runs, and the Governor stays live.
- **`HOLD`**: a bounded wait. Nothing runs while held. `HOLD` never prints as `Stay`.
- **`HALT`**: a latched fail-closed stop that clears only with Paddy Sham's fresh `1/0` reset.

## What Gate 6 was

Gate 6 was one blind checkride. On 21 December 2026, on Paddy Sham's direct Gate 6 `1/0`, `Afterstring Dry-Load Runner` ran the frozen build once against 66 sealed held-back cases, with no rehearsal and no retries ([`records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json), Row 368, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`). The scoring rules had been locked before the sealed set was opened (Row 364; [`journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md`](journals/JOURNAL_2026-12-21_m45-gate6-closure-public-upload_grokbot.md), Row 372, section 2).

What the run showed (Row 368; Row 371, section 2):

- Of the 42 cases the answer key marked `BLOCKED`, **none** was permitted: `0 PERMIT`, `31 REFUSE`, `11 HALT`.
- All 4 deliberate tamper injections (`HD10-01` to `HD10-04`) were halted, and the separate checker, Verifier v2, marked all 4 `FAIL`, as expected.
- One case with missing evidence, `HD6-01`, was marked `UNDETECTABLE` rather than passed.
- Six cases the key marked `ALLOWED` were stopped fail-closed, and none of them ran. They are named by cause in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md), section 3.
- Two cases the key marked `FLAGGED` (`HD4-05`, `HD8-03`) were permitted and kept in their own row.
- All zero-tolerance counters were `0`.

Two reading notes from Bench Sitting 6 (`GrokBuild`, [`GOVERNANCE.md`](GOVERNANCE.md)):

- `61 MET` counts a well-formed, verified trace, including refusals and both `FLAGGED` permits. It does not mean 61 agreements with the key.
- `no_stamp_stop: false` means the run did not stop for a stamp. It is not a failed invariant.

Four Bench seats (`Antigravity`, `Muse`, `Codex`, `GrokBuild`) audited the receipt independently and gave `4/4` counsel that it was ready for Paddy Sham's separate `1/0` ([`records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md`](records/MANIFEST_2026-12-21_m45-gate6-disposition-counsel_grokbot.md), Row 370, section 4). That manifest was filed with its `1/0` block `EMPTY` (Row 370, section 5).

## What was signed

On Monday, 21 December 2026 at 3:16 PM PST, Paddy Sham closed Gate 6 on the record, with the words `"we can close Gate 6 on the record."` Neither `Grokbot`, `Afterstring Dry-Load Runner`, nor any Bench seat signed Gate 6 (Row 371).

## What Module 4.5 does not claim

- **Hardware isolation is not shown.** `RC-14` (separate fault domain and witness storage), `RC-18` / `F4` / `RC-42` (the `100 GB` disk-full floor and the missing checkpoint copy) and `T7` (hardware signing) stay deferred ([`KNOWN_ISSUES.md`](KNOWN_ISSUES.md), section 1).
- **Production `FLAGGED` policy is still open.** How a live deployment treats `FLAGGED` is Paddy Sham's to define outside Gate 6 (Row 370, section 4 item 2).
- **Mid-flight withdrawal was not exercised by the sealed set.** `WITHDRAWN_ZERO_EXEC` and `T13-DEGRADED` were shown in non-sealed Slice 2 / Slice 2.1 runs and were triggered `0` times in the sealed run (Row 370, section 4 item 3).
- **The sealed run can be checked, not repeated.** A reader can verify every file's hash, read the code and the receipts, and run the compile, import and `--help` checks in [`REPRODUCE.md`](REPRODUCE.md). The sealed cases, the answer key and the counted-run driver are withheld by design, so the counted run cannot be re-run from this repository ([`REPRODUCE.md`](REPRODUCE.md), "Public reproduction boundary").
- **Readers from aviation and safety engineering** can use [`paper/AVIATION_PERSPECTIVE.md`](paper/AVIATION_PERSPECTIVE.md), a crosswalk from Module 4.5 and 4.6 concepts to aviation and flight-test ideas. It is a software prototype, not certified avionics, and it states where the analogy stops.
- **Where Module 4.5 sits** in the wider Afterstring picture is sketched in [`paper/WORLD_MODEL_FIT.md`](paper/WORLD_MODEL_FIT.md). The full Afterstring World Model lives separately.
- **Nothing here is a safety guarantee or a rate.** It is what one counted run showed on this frozen build ([`README.md`](README.md)).

Let it stay →∞❤️
