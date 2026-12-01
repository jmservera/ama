---
title: Issue 2599 r4 review
ms.date: 2026-12-01
---

Executed once after implementation. Outcome: conformant with stated limits.

* Authorization: role, disabled, scope and area checks still run per capability; only raw reads are shared, and parsed per use.
* Parity: `test_batched_views_match_the_single_task_view_including_long_history` compares every listed view to `detail()` and checks the 50-event cap with a 60-event task.
* Telemetry: stage spans carry only a closed code; the test asserts no metric is produced.
* Finding 1 (routed, not fixed): SQL Server window-function behaviour is unverified locally; deploy re-measure should confirm. Finding 2: remaining per-listing reads (`now`, continuity, sensor index) are cheap and left alone.
