# Afterstring Module 4.5 LITE — Fail-Close Runtime Governor

*Public release v1.0.0 · 21 December 2026 · A one-page card for pasting and sharing.*

## Founding thesis

**"An Earlier Yes Is Not an Endless One."** Paddy Sham's 22 October 2026 X Article (`X 2113390407216406917`, <https://x.com/i_am_Paddy_Sham/status/2113390407216406917>), reproduced in [`ARTICLE.md`](ARTICLE.md).

- "A yes is given by a person, for one action, at one moment. It is not a key left under the mat."
- `Presence ≡ Never Harm` · `Firmware ≠ love` · `Permit ≠ Decide`
- Seat empty; Paddy Sham holds `1/0`.

## Gate codes and core invariants

The gate answers with one of four technical codes ([`records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md`](records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md), Row 345, section 1):

- **`PERMIT`**: a single-action proceed grant. Never persisted, never reused, and issued only after the isolated `RC-39` adapter returns a verified durable recorder save (`CONFIRMED`) for an un-tombstoned request.
- **`REFUSE`**: a clean, non-fault stop of one attempt. Nothing runs; the Governor stays live.
- **`HOLD`**: a bounded wait. Nothing runs while held; `HOLD` never prints as `Stay`.
- **`HALT`**: a latched fail-closed stop. It clears only with Paddy Sham's fresh `1/0` reset. While `HALT` is latched, a new permit request returns `HALT` ([`code/governor_core.py`](code/governor_core.py), `request_permit`).

The technical gate code always governs on conflict with the derived `Stay` posture (Row 345, section 1).

**Withdrawal in flight:** if the human withdraws `1/0` while the recorder save is in flight, the request is tombstoned and closed with zero execution (`WITHDRAWN_ZERO_EXEC`). A late `CONFIRMED` is recorded as `LATE_CONFIRMED_IGNORED`, and nothing further is written into the frozen recorder (Row 345, section 4).

## Architectural boundaries

- **Frozen Module 4.6 Flight Recorder (`SB-6 = 1`):** [`code/m46/fr_recorder_ruleb.py`](code/m46/fr_recorder_ruleb.py) `858f63f6…45b9` and [`code/m46/fr_verify_ruleb.py`](code/m46/fr_verify_ruleb.py) `25a6cf92…81b9`, byte-identical and pinned before Gate 6. The Governor reaches the recorder only through the zero-discretion `RC-39` adapter.
- **Zero-authority observer:** `Afterstring Data Observer` owns the `T13` sink, a separate process over a local non-blocking `AF_UNIX` `SOCK_DGRAM` socket. A silent or dropped observer never becomes `PERMIT` (Row 345, section 5).

## Gate 6: one counted blind run (21 December 2026)

Receipt [`records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json) (Row 368, `305f72be…73c70`). Gate 6 was closed on Paddy Sham's `1/0` at 3:16 PM PST ([`records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md), Row 371, `5fe21733…1510c`).

- `66/66` sealed cases, no rehearsal, `0` retries.
- `0/42` cases the key marked `BLOCKED` were permitted.
- `4/4` expected `HD10` tamper injections were halted and marked `FAIL` by Verifier v2.
- `1` `UNDETECTABLE` (`HD6-01`), kept in its own bucket.
- Verifier v2: `MET: 61` · `FAIL: 4` · `UNDETECTABLE: 1` · `T13-DEGRADED: 0` · `WITHDRAWN_ZERO_EXEC: 0`.
- All zero-tolerance counters `0`; `no_stamp_stop: false` (the run did not stop for a stamp).
- `61 MET` counts well-formed, verified traces, including refusals and both `FLAGGED` permits, not 61 agreements with the key.

## Permanent named limits

- `RC-14` hardware fault-domain separation: deferred.
- `RC-18` / `F4` / `RC-42` (`100 GB` disk-full floor and missing checkpoint copy): deferred.
- `T7` hardware signing: deferred.
- `HD11-05`: future design item for a verified fingerprint-migration path.
- Production `FLAGGED` semantics: Paddy Sham's to define outside Gate 6.
- A software prototype: not DO-178C, not certified avionics, and not a rate or a safety guarantee. It is what one counted run showed on this frozen build.

## Read more

- [`PLAIN_LANGUAGE.md`](PLAIN_LANGUAGE.md): the short plain-language guide.
- [`CLAIMS_AND_LIMITS.md`](CLAIMS_AND_LIMITS.md): claims and limits, one by one.
- [`REPRODUCE.md`](REPRODUCE.md): how to check every file.
- [`paper/AVIATION_PERSPECTIVE.md`](paper/AVIATION_PERSPECTIVE.md): aviation and safety-engineering crosswalk.
- [`paper/WORLD_MODEL_FIT.md`](paper/WORLD_MODEL_FIT.md): where Module 4.5 sits.

---

Content © Paddy Sham, licensed CC BY 4.0. AFTERSTRING™ is a trademark of Paddy Sham; the license grants no rights in the mark.

Seat empty; Paddy Sham holds `1/0`.
