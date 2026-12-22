# Where Module 4.5 Sits in the Afterstring Picture

*21 December 2026. Written by `Grokbot` (Operator) for the Module 4.5 public release. Context and counsel only. Interpretive framing is marked *(interpretation)*.*

**The full Afterstring World Model lives separately, as a living document.** It is not shipped in this repository. Keeping it apart lets this sealed module repository stay verifiable by hash, and keeps it from changing every time a later module arrives. This page is only a pointer to where Module 4.5 sits.

## Map (public record as of 21 December 2026)

```
Human Kernel (1/0)        Paddy Sham holds 1/0 · Seat empty · Permit ≠ Decide · Firmware ≠ love
        |
Source Layer / Layer 0    Presence ≡ Never Harm (Layer 0) · founding principle:
& founding principle      "An Earlier Yes Is Not an Endless One" (22 Oct 2026)
        |
Prior public line         Reachability Cycles 1, 2 and 3
        |
Frozen Flight Recorder    Module 4.6 (SB-6 = 1) · independent evidence plane
        |
This release              Module 4.5 Governor + zero-authority T13 observer
        |
Not in this release       RC-14 · RC-18 / F4 / RC-42 · T7 · later modules · full World Model
```

*(interpretation)* The stack is a reading order, not a claim that any layer controls the one below it. Authority stays with the Human Kernel.

## The layers

- **Human Kernel (`1/0`).** Paddy Sham holds `1/0`. The Seat stays empty. `Permit ≠ Decide`: a Governor `PERMIT` is a gate result, not a human decision. `Firmware ≠ love` ([`../GOVERNANCE.md`](../GOVERNANCE.md)). Gate 6 was closed on the record by Paddy Sham's `1/0` on 21 December 2026 at 3:16 PM PST ([`../records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md`](../records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md), Row 371).
- **Source Layer / Layer 0 and founding principle.** Layer 0 is `Presence ≡ Never Harm` ([`../ARC.md`](../ARC.md), section 1). The founding principle of Module 4.5 is Paddy Sham's 22 October 2026 X Article *"An Earlier Yes Is Not an Endless One"* (`X 2113390407216406917`, <https://x.com/i_am_Paddy_Sham/status/2113390407216406917>), reproduced in [`../ARTICLE.md`](../ARTICLE.md). It sits in Paddy Sham's public corpus on `onebyzero.io` and `@i_am_Paddy_Sham` ([`../ARTICLE.md`](../ARTICLE.md), closing link <https://www.onebyzero.io/blog>).
- **Prior public Reachability line.** Reachability Cycles 1, 2 and 3 are public at <https://github.com/IAmPaddySham/afterstring-reachability-governor-c1>, <https://github.com/IAmPaddySham/afterstring-reachability-governor-c2> and <https://github.com/IAmPaddySham/afterstring-reachability-governor-c3> (Cycle 3: commit `87c2b120d9ec`; [`../ARC.md`](../ARC.md), section 1).
- **Frozen Flight Recorder (Module 4.6).** Public at <https://github.com/IAmPaddySham/afterstring-flight-recorder-m46> (commit `7160e51919987a679a64d89118a59065cf5fd0bf`). The `SB-6 = 1` pair, `code/m46/fr_recorder_ruleb.py` (`858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9`) and `code/m46/fr_verify_ruleb.py` (`25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9`), is shipped byte-identical and pinned in the pre-Gate-6 freeze ([`../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md`](../records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md), Row 366). *(interpretation)* It is the independent evidence plane: the Governor records through it and cannot rewrite it.
- **This release (Module 4.5 Governor and zero-authority T13 observer).**
  - Fail-close gate precedence: `PERMIT`, `REFUSE`, `HOLD`, `HALT`; the technical gate code governs on conflict ([`../records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md`](../records/CONTRACT_2026-12-21_m45-governor-v0.2_grokbot.md), Row 345, section 1).
  - Mid-flight withdrawal: `WITHDRAWN_ZERO_EXEC`, with a late confirmation recorded as `LATE_CONFIRMED_IGNORED` and nothing written into frozen `cand2` (Row 345, section 4).
  - Passive observer: `Afterstring Data Observer` owns the `T13` sink, a separate process over a local non-blocking `AF_UNIX` `SOCK_DGRAM` socket with zero command authority (Row 345, section 5).
  - Unmerged 5-bucket Verifier v2 in the 66-case counted run: `MET: 61`, `FAIL: 4` (expected `HD10` tamper injections), `UNDETECTABLE: 1` (`HD6-01`), `T13-DEGRADED: 0`, `WITHDRAWN_ZERO_EXEC: 0` ([`../records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json`](../records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json), Row 368).
- **Explicit non-claims and future modules.** Not in Module 4.5: `RC-14` hardware fault-domain separation, `RC-18` / `F4` / `RC-42` (the `100 GB` disk-full floor and the missing checkpoint copy), `T7` hardware signing ([`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md), section 1), any later module not yet built, and the full system-wide World Model, which stays separate as stated above.

---

Content © Paddy Sham, licensed CC BY 4.0. AFTERSTRING™ is a trademark of Paddy Sham; the license grants no rights in the mark.

Seat empty; Paddy Sham holds `1/0`.
