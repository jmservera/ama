---
title: Issue 2190 plan, 2026-11-30
ms.date: 2026-11-30
---

* [x] Phase 1: research and critique (done above).
* [ ] Phase 2: add `page.mouse.move(0, 0)` before the hidden assertion in `src/api/checks/employee_chat_browser_check.py`; run the check 6 times; ruff format/check, mypy, `test_employee_chat_settle`, `test_accessibility_baseline`, `test_content_standard` untouched (no web file edited).
* [ ] Phase 3: changes record with per-criterion table, review, local commit. Tier FULL (src changed) but `rpi-checks.py --all` is coordinator-owned.

Details: [details](../../details/2026-11-30/issue-2190-live-details.md).
