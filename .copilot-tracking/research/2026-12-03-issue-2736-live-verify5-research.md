---
title: Issue 2736 verify5 research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

* Revision `ca-cutover-test-demo-api--0000317` (image `bb6d6024f`) is healthy at 100% traffic.
* The safety question on ZF-2025-0122 and ZF-2025-0148 is still withheld (`isolation-withheld`). The log is now readable: `gate=citation scope=other-case match_len=7 field=nomination_records.n.corrections.n.raised_by` on both cases.
* The colliding field is proven: `raised_by` on another case's nomination correction. Its closed vocabulary (`CORRECTION_RAISERS` = Resident, Representative, Officer) has one 7-character label, `Officer`. `raised_by` is an intake field, so `_is_high_sensitivity_path` treats the label as a sensitive value, and the citation text of ordinary workflow sources (for example "the named officer") collides with it.
* Isolation fix: exempt only an exact closed-vocabulary role label at a `raised_by` leaf; every other value on that path and every other path stays withheld.
* Staff grounding 0 of 6 vs 2 of 6: SG-003 ("Is the BSI overview the full PAS 2035 standard?") is routed rules-first because the name "PAS 2035" matches the `pas2035` intent, so a reference question in a case chat gets the fixed case-rule message and never reaches the grounded reference answer. Other items: the judge cites missing typed citation metadata that the API's trimmed citation text does not expose, so those are a harness floor, not a product defect. Code on 0000317 only differs from 0000316 by logging, so no rerun of the judge was made.
* Evidence: `docs/reference/research/issue-2736-live-verify5-2026-12-03.md`.
