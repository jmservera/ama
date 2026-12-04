---
title: Issue 2599 listing views stage SQL round trips and set-based reads (2026-12-01)
description: Statement census of the proposals listing at 46 cases, the per-case reads, the set-based fix, the regression test and a per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo. Local statement counts only; nothing deployed or changed in Azure. Refs #2599. Follows [the CPU profile](./issue-2599-views-stage-cpu-profile-2026-12-01.md). The owner re-measure of revision 0000276 (brief, 2026-12-01) shows `listing.views` at 25 to 31 s with the app under 0.15 vCPU over 46 distinct cases (about 0.55 s per case), so the stage waits on SQL. That re-measure note is not in this worktree and is not reproduced here. `sensor_consumer.py` is untouched.

## Statement census (SQLite trace, 46 quality-evidence cases, 46 tasks)

| Read | Before | After | Where |
| --- | --- | --- | --- |
| Case row `SELECT body FROM cases WHERE id=?` | 46 | 0 (one `IN` read) | `authorize` |
| `now()` clock read | 49 | 4 | `snapshot`, `admission`, `release_reference` |
| Readings (window and future) | 92 | 2 | `sensor_view.capture_source` |
| Home controls, index marker, two COUNTs, trigger guard, control bodies | 7 x 92 | 1 each, plus 1 for bodies | `sensor_view._controls`, run twice per home |
| `meta` procurement | per works case | once | `snapshot` |
| Release, continuity, admission, suspension | 1 per capability | unchanged | `once` memo |
| Total | 753 (16 per case) | 27, flat in cases | |

The 46-case figure is a local seed: each extra case is a clone of `ZF-1` with three sensors and one quality-evidence task, so the live per-statement latency and case content are not reproduced.

## Fix

* `Assistants._prefetch_views` (under the new span-only `listing.prefetch` stage inside `listing.views`) reads the page's case rows in chunked `IN` statements and seeds the listing memo; it reads the clock once and loads `sensor_view.SensorReads` for all quality homes.
* `SensorReads` reads window, future, before and after readings with `ROW_NUMBER() OVER (PARTITION BY home_id)` (chunks of 100 homes, three parameters each), each home's indexed sensors in one statement and the control bodies in chunks of 500. `_controls` shares the global markers across homes.
* `capture_source` and `consent` use a stored answer when present and otherwise read the one home as before, so a failed prefetch changes statement count, never the answer, and consent still fails closed.
* No meter instrument or event field was added; `listing.prefetch` is a span name only.

## Regression tests

`ListingReadCount.test_listing_statements_do_not_grow_with_46_cases` bounds total statements at 40 and the per-kind reads (it failed before the change: per-case row reads). `test_set_based_sensor_reads_match_the_single_task_view_for_each_consent` compares the listing with `detail` for eight homes including a declined home.

## Validation

* `src/api` `test_quality_sensors` and `test_assistants`: 387 tests OK (168 skipped, MSSQL).
* Ruff clean; api mypy clean; core mypy 3 errors identical to baseline (OTLP stubs, unused ignore). Core `test_telemetry` has 2 errors identical at baseline (OTLP exporter missing).
* The window-function and `IN` SQL was run on SQLite only. Azure SQL was not exercised.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven earlier, unchanged | Earlier notes (#2650, #2656) |
| rai-metrics returns clean 24 h metrics | Unproven | Live `blocked` on persisted events over 10,000; not changed here and needs a gated deploy |
| Proposals under 10 s live | Unproven | Per-case round trips removed locally (753 to 27 statements); needs a gated deploy and live re-measure, not done |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset |
