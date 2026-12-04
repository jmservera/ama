---
title: Issue 2736 alert endpoint 503 research
ms.date: 2026-12-03
---

Refs #2736. Task 2736-alert503. Research disposition: executed. Planning Readiness: Ready.

## Evidence (live revision 0000319, log-cutover-test, 2026-12-03)

* AppRequests, last 3 h: 12 GET 503 with median 15.1 s, in triplets (for example 07:02:04, 07:02:51, 07:00:41 UTC); 2553 GET 200 with median 5 ms. The failed operations carry `otel.status_description=HTTPError:http_503` and one failed `db.transaction` dependency (15.0 s, result code 2).
* Container console (single replica): each triplet is `GET /api/law/alerts`, `GET /api/assistants` and `GET /api/assistants/simulation/quality`, all 15.1 to 15.6 s. The assistants pair logs `exc=ProgrammingError cause=sql-write-lock-busy`; the alert route logs `Rule alert service unavailable exc=ProgrammingError`.
* The 15 s is `LOCK_WAIT_MS = 15000`, the `@LockTimeout` of `sp_getapplock N'zavaforward_write'` in `mssqlstore.BEGIN`. Another request held the exclusive write lock for the whole wait (slow `GET /api/assistants/proposals` 17 to 34 s and chat `ask` 10 to 22 s ran just before each triplet).

## Cause in code

* `_rule_alerts` (`src/api/src/zava_forward/api/server.py`) builds the engine lazily with `app.rule_engine()`; its `except Exception` turns any error, including the lock timeout, into the 503 "Rule alert service unavailable." and the UI text "Alert coverage unknown".
* `RuleEngine.__init__` (`src/core/src/zava_forward/core/rule_engine.py`) always opens `law.rules.transaction()`, which takes the SQL write lock, to run idempotent DDL (`IF OBJECT_ID ... IS NULL`) and read the ledger kind. The schema already exists in the demo, so the write lock buys nothing.
* While the lock is contended the constructor fails, `app.engine` stays `None`, and every case-page `GET /api/law/alerts` repeats a 15 s wait. `alerts()` itself only reads, so once the engine exists the route needs no write lock. The same constructor runs from `check_case` after a commit.
* Precedent: `LawStore` and `MssqlDb._schema_current` already skip the locked DDL path when the schema is current (issue #2244).

## Not the cause

Not a cold start, blob or timeout in the route itself, and not a missing dependency: the failing dependency is the SQL write lock; the route has no other 15 s wait.

## Decision

Add a read-only schema-current check to `RuleEngine.__init__` for SQL Server so the engine builds without the write lock when its tables and append-only guards exist. Missing or wrong-kind schema still takes the locked path and reports errors; real lock or SQL failures still return the same 503 and wording.

## Out of scope, recorded as follow-ups

* `GET /api/assistants` and `/api/assistants/simulation/quality` also open write transactions (`assistants.registry`, `simulation_state`) and still queue on the lock; their 503 text is unchanged.
* The holder of the lock for more than 15 s (the proposals listing, 17 to 34 s) is not proven; it needs a trace of write-lock holders.
* The alert route log line does not name the cause token; the handler stays unchanged.

## Acceptance criteria for this goal

| Criterion | Status | Evidence |
| --- | --- | --- |
| Endpoint identified | Proven | `GET /api/law/alerts` in console log and App Insights |
| Why 503 and why 15 s | Proven for lock timeout; the engine constructor as the alert-route lock taker is code-derived | Section above |
| Fixed in code | Pending implementation | See changes record |
| Regression test | Pending implementation | See changes record |
| Live test as test user | Unproven for this commit (no deploy by this worker) | Coordinator deploys |
