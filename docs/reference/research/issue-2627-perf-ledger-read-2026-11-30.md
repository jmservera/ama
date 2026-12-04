---
title: Issue 2627, demo chat and slow endpoints, ledger read cost
description: Live slow-request evidence, root-cause analysis and the local fix for the AI consumption ledger read, with a per-criterion table
ms.date: 2026-11-30
---

Synthetic demo only, desktop only. Refs #2627. No Azure resource was created or changed.

## Live baseline (2026-11-30, 15:53 to 15:59 UTC)

Source: Log Analytics workspace `log-cutover-test`, table `ContainerAppConsoleLogs`, lines containing `http-slow`, app `ca-cutover-test-demo-api`. No credentials were read.

| Request | Observed seconds |
| --- | --- |
| POST chat ask | 5.3, 5.7, 8.7, 19.1, 37.0, 68.0 |
| GET `/api/briefing` | 19.0, 43.9, 48.8 |
| GET `/api/ai/priority` | 9.4, 9.7, 10.1 |
| GET `/api/handoffs` | 9.4 |
| GET `/api/cases` | 9.6, 10.4 |
| GET `/api/assistants` | 9.7 |
| GET `/api/me` | 4.1 |
| GET `/api/map` | 1.0 to 3.4 |

Cheap in-memory reads such as `/api/me` and `/api/ai/priority` show the same 9 to 10 s, so the wait is shared.

## Cause found in code

* `Consumption._read` parsed the whole `ai-consumption` partition (up to 10000 rows) in every ledger call.
* `assistant_events` has only a primary key on `id`, so the `task_id` filter scanned the table.
* Every ledger call runs in `assistants._transaction`: new SQL connection, SERIALIZABLE, and the `zavaforward_write` application lock that store writers also take while holding `dblock`; readers then wait in `_SyncLock`. This chain is an inference from the code and the uniform delay, not a measured trace.
* `usage_warning` took that exclusive transaction to read on each chat panel render, and `window_use` compared ISO strings with the float `at`, raising a TypeError that `usage_warning` swallowed, so the warning never showed once a call was reserved (pre-existing, fixed because it sits on the changed read path).
* Seeding was already cached per 15-minute slot (`demo_chat_seeded`); only a refused seed is retried per call, which an existing test requires.

## Change

* `Consumption._read` keeps parsed rows, fetches only rows at or after the last cursor, and reloads fully when the row count disagrees (rolled-back write or out-of-order insert). Shape validation, `MAX_EVENTS` and limits are unchanged.
* `window_use` reads through a lock-free `reading()` connection and parses ISO times.
* Index `ix_assistant_events_task (task_id, at)` added idempotently in `migrate` for SQLite and SQL Server.
* Tests in `src/core/tests/test_ai_consumption.py`.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Cache the seeded meter per slot | Proven (already in place) | `chat_demo_meter._seed` flag; `test_same_slot_is_idempotent_and_the_next_slot_renews_the_authority` passes |
| Avoid full-partition reads per reserve | Proven locally | `test_reads_fetch_only_new_rows_and_match_a_cold_read`, `test_a_rolled_back_write_does_not_leave_a_phantom_row` |
| Caching or paging for the slow endpoints | Unproven | No endpoint compute defect found; waits are lock-shared. No endpoint cache added; effect on briefing, handoffs, priority and map is not measurable without a deploy |
| Meter validation and ZF_ASSIST_* limits unchanged | Proven | No edit to validation or limits; the ledger suites pass; `test_oversize_partition_is_still_held` |
| Tests added | Proven | four tests in `test_ai_consumption.py` |
| No agents hosting or tracing change | Proven | diff touches only `src/core` ledger, assistants migration and tests |
| Live speed-up on the demo | Unproven | Needs an image build and deploy, which this task does not do (no push); re-measure the `http-slow` query above after deploy |
