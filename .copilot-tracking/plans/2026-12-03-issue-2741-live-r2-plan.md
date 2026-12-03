---
title: Issue 2741 live round 2 plan
description: Plan to split multi-id briefing markers and prove criteria live
ms.date: 2026-12-03
---

* [x] Phase 1: split comma or semicolon separated case ids in `briefing_items` (src/core ai_tasks.py).
* [x] Phase 2: test in `src/api/tests/test_ai_tasks.py`.
* [x] Phase 3: validate (api and core suites sequentially, ruff, mypy); full tier applies (src change), local only.
* [x] Phase 4: research note with per-criterion table, index and log entry. Live after-state needs a redeploy, not authorised: no production changes.

Details: [details](../details/2026-12-03-issue-2741-live-r2-details.md)
