---
title: Phase details for issue 2599
ms.date: 2026-11-30
---

* P1: in `_enqueue_task`, when `row is not None and mode == "proactive"`, read the task's events and skip the `invocation` event if one with `mode` proactive exists. A new task, a reactive request, and a requeue from stale or disabled still record.
* P2: `_worker` runs the pending-task SELECT through `self._read_connection()` with `self.now(db)`; claim and execute keep `transaction()`.
* P3: `ScanInvocationEvents` in `test_assistants.py`: four scans leave the invocation count equal to the task count; reactive then proactive still gives both modes (existing test covers).
