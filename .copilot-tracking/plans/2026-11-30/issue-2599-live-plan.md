---
title: Plan for issue 2599 retry-storm fix
ms.date: 2026-11-30
task_id: issue-2599
---

* [x] P1 Suppress repeat proactive `invocation` events for an existing task (`assistants._enqueue_task`).
* [x] P2 Idle worker poll on `_read_connection` instead of the exclusive write lock (`assistants._worker`).
* [x] P3 Regression tests in `src/api/tests/test_assistants.py` (event count stable over scans; poll takes no write lock).
* [x] P4 Validate (targeted tests, mypy, ruff), tier FULL because `src/` changes; no `rpi-checks.py --all`.
* [x] P5 Live proofs and per-criterion table in the changes record; no push, no Azure mutation.

Details: [phase details](../../details/2026-11-30/issue-2599-live-details.md). Critique: [critique](issue-2599-live-critique.md).
