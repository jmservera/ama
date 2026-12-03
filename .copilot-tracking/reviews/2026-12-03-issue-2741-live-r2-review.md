---
title: Issue 2741 live round 2 review
description: Single post-implementation review
ms.date: 2026-12-03
---

Review executed once. Outcome: conformant locally; live proof of the fix outstanding.

* Boundary: `ai_tasks.briefing_items` marker split, `test_ai_tasks.py`, research note, index, log.
* Checked: a marker with any unknown id stays unresolved (tested); frozen prompt, top-level `verified` and review record untouched; withheld-value filtering applies afterwards to `citations` and `unresolved`; api 164 and core 70 targeted tests OK; ruff and api mypy clean.
* Finding 1 (follow-up): redeploy needed for live proof; not authorised.
* Finding 2 (follow-up): top-level `unresolved` still holds joined markers.
* Finding 3: full api discovery run not completed; targeted suites only.
