---
title: Issue 2599 r4 critique
ms.date: 2026-12-01
---

Executed once on the final candidate plan. Verdict: approve with conditions, applied directly.

* Condition 1: memoise raw rows, not parsed objects, so no cross-capability mutation. Applied.
* Condition 2: authorization checks (role, disabled, scope, area) still run per capability; only the reads are shared. Applied.
* Condition 3: the windowed query keeps the `at DESC, id DESC` order and the 50-row cap, and a zero-event task reports total 0. Applied; tested with a 60-event task.
* Condition 4: spans carry only the closed stage code; no meter or event fields. Applied.
* Residual: window-function behaviour on SQL Server is not run here (no SQL access); stated as unproven locally.
