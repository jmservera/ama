# Research: issue 2627, slow chat and endpoints (2026-11-30)

Research disposition: executed. Planning Readiness: Ready.

## Evidence

* Live log (ContainerAppConsoleLogs, workspace log-cutover-test, 2026-11-30 15:53 to 15:59 UTC, no secrets): chat ask 5.3 to 68 s, `/api/briefing` 19 to 49 s, `/api/ai/priority` 9.4 to 10.1 s, `/api/handoffs` 9.4 s, `/api/cases` 9.6 to 10.4 s, `/api/me` 4.1 s, `/api/assistants` 9.7 s, `/api/map` 1.0 to 3.4 s. Cheap in-memory reads share the same 9 to 10 s delay, which points at a shared wait, not per-endpoint compute.
* `chat_demo_meter._seed` already caches the seeded `(label, configuration, limits)` tuple on the ledger per 15-minute slot (`demo_chat_seeded` flag), so the seed is not repeated on success. A failed seed is retried every call.
* `Consumption._read` (`ai_consumption.py`) reads and JSON-parses the whole `ai-consumption` partition (up to `MAX_EVENTS` 10000 rows) on every `reserve`, `complete`, `dispatch_check`, `window_use` and others. `assistant_events` has a primary key on `id` only, so `WHERE task_id=?` is a table scan.
* `assistants._transaction` opens a new SQL connection, sets SERIALIZABLE and takes `sp_getapplock zavaforward_write` Exclusive (`mssqlstore.BEGIN` shows the store writers use the same app lock, with `dblock` held). `chat_demo_meter.usage_warning` calls `window_use`, which takes that exclusive transaction just to read, on each chat panel render.
* Inference (not measured in isolation): a ledger transaction that scans and parses thousands of rows holds the app lock for seconds; store writers wait on it while holding `dblock`, and `_SyncLock.__enter__` (`_sync`, needs `dblock`) then stalls every reader. This matches the uniform 9 to 10 s.
* `/api/map`, `/api/handoffs`, `/api/ai/priority` are in-memory over `store.cases`; no compute defect found, so no endpoint-level cache is justified.

## Per-criterion status

Filled in the changes record after implementation.
