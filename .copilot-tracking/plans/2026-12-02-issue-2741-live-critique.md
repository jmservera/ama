---
title: Issue 2741 live plan critique
description: One independent critique pass (rubber-duck agent) and dispositions
ms.date: 2026-12-02
---

Execution: once, rubber-duck agent, over research, plan and details. Verdict: Proceed with changes. No repeat critique.

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | Post-processing after `finish` would let the review record diverge from displayed text | Applied. Item shaping moves inside `finish` (new `item_facts` argument on `run_text_task`), before the comparison record is written, so `shown_output`, `text` and statements agree. Test accept path text equals displayed text. |
| 2 | Server-matched facts could overstate support | Applied. Matches go in a separate `matched_sources` list, shown under their own label ("found in the case record, not cited by the model"), and never count as citations or verification. Contradictory days and unsupported safety claims are flagged. |
| 3 | Bare case id handling does not change `verified` | Applied as documented: top-level `verified`, `unresolved` and review gating stay unchanged. A bare id becomes a case reference on the item only. An item with a case reference but no cited or matched source stays visible with a plain "no checked source" line; an item with neither is dropped. |
| 4 | Withheld values and cache | Applied. Matched sources pass through the same withheld-value filter as citations in `finish`; the briefing cache key and invalidation are unchanged. Existing role-policy cache tests are re-run. |
| 5 | Prompt change changes release binding | Accepted and documented. The prompt hash feeds the release binding; after deployment the briefing release must be re-authorised or the briefing falls back to rules. No bypass is added and no redeploy is made here. |
| 6 | Source-string UI test cannot prove behaviour | Applied. A local Playwright render of the briefing against a local app with a scripted model supplies the rendered proof (links, empty state, counts); a source-level assertion remains as a regression guard. |
