---
title: Issue 2741 live verification changes
ms.date: 2026-12-03
---

Documentation only. No source, infrastructure or Azure estate change (a temporary Foundry evaluator version was created and deleted).

* Added `docs/reference/research/issue-2741-live-verify-2026-12-03.md` and its evidence folder (two screenshots, eval summary JSON).
* Updated `docs/reference/README.md` and `docs/reference/log.md`.

## Per-criterion proven and unproven

| Criterion | Status | Reason |
| --- | --- | --- |
| No greeting as an item | Proven | Live briefing, 3 statements, none a greeting |
| Items cite sources with openable references | Partly proven | Case links open; record-matched sources shown; model citations 0 of 3 |
| Content matches case data | Unproven | Statements vary per call; 2 of 3 sampled carried unresolved flags |
| Regression tests | Proven earlier, not re-run | Tests merged in #2743; no source change here, so focused tier |
| Telemetry keeps working | Proven | invoke_agent spans with model and tokens; zero failed spans after deploy (short window) |
| Chat Read saved document on grounded sources | Proven | Buttons equal grounded documents in each answer |
| Alerts panel without plain-language checkbox | Proven | 0 checkboxes |
| Staff grounding no regression | Not met | 1 of 6 live vs 2 of 6 baseline; SG-003 regression, qualified |

Validation: link and diff review only; hosted CI not run (nothing pushed).
