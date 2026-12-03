---
title: Issue 2773 r3 changes
ms.date: 2026-12-03
---

Tier: focused (documentation and evidence only; no src change, so no full gate). Planned: add the r3 research note and evidence, index row, log entry. Azure: read-only (revision list, log queries); no estate change.

Per-criterion table (to be completed at implement-done)

Changes: added `docs/reference/research/2026-12-03-issue-2773-live-r3.md` and its evidence folder; index row; log entry. No src change; the r2 fix is already live in image `1bd16e328` (revision 0000329).

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find the last 3 evaluations and the 70% run | Proven | First pass note |
| Explain why the last 3 were worse | Proven (evaluation design; logs) | First pass note |
| Run 5 to 10 more evals | Proven (7 plus 2 earlier) | `results_a.json`, `results_b.json` |
| Do not revert the relaxations | Proven (no source change) | Git diff |
| Do not break chat, telemetry, isolation | Proven by no source change; broad gate not run | Git diff |
| Live 6-character withhold gone | Proven | r2 note, log table |
| Live 8-character `gap.source` withhold gone | Proven as a negative result on 0329 and 0330 (not a targeted probe) | `other-case-withheld-by-revision.tsv` |
| 10-character invoice status, 9-character route withholds | Unproven: values not identified, other cases' data not read | Routed to #2736 |
| Reach 21/30 reference score | Unproven: different sample and judge; no new runs | r2 note |
