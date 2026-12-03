---
title: Issue 2741 live round 3 details
ms.date: 2026-12-03
---

* Evidence under `docs/reference/research/2026-12-03-issue-2741-live-r3/`: two screenshots and a redacted probe output checked for the sign-in id.
* Tests: `test_ai_tasks`, `test_briefing_hax_states` from `src/api` with the documented PYTHONPATH.
* Divergence rule: a real defect found would be fixed in `src/core` with a test and move the task to the full tier; none was found.
