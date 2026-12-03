---
title: Issue 2736 alert 503 changes
ms.date: 2026-12-03
---

Refs #2736. Task 2736-alert503. Tier FULL (src change). The coordinator runs the full gate; this worker did not run `rpi-checks.py --all`. Research: [research](../research/2026-12-03-issue-2736-alert503-research.md).

## Changes

* `src/core/src/zava_forward/core/rule_engine.py`: new read-only `RuleEngine._schema_current`; `__init__` returns early on SQL Server when the tables and append-only guards exist, so building the engine no longer queues on the SQL write lock (15 s `@LockTimeout`, the 503). Missing, wrong-kind or unreadable schema takes the unchanged locked path or propagates; the route keeps its 503 and wording.
* `src/core/tests/test_rule_engine_schema_current.py` (new): current schema opens no transaction (ledger and trigger forms); missing table, missing trigger and wrong ledger kind still take the locked path; a failed schema read propagates. Two of the three fail without the fix.
* `src/core/tests/test_rule_engine.py`: the SQL Server stub reports an empty schema for the new read-only query so its fresh-database assertions still run.

## Validation (focused tier plus FULL-tier note)

* `unittest` in `src/core` for `test_rule_engine`, `test_rule_engine_schema_current`, `test_regulatory_chat`: 62 tests OK.
* `ruff check` and `ruff format --isolated --line-length 100 --check` on the three files: clean.
* `python3 -m mypy` in `src/core`: 3 errors in 2 files, identical to the baseline without my change (telemetry.py import stub, device_provision.py unused ignore); none in changed files.
* Not run: `src/api` suite (SQLite path unchanged), `rpi-checks.py --all`, any live deploy.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Endpoint identified | Proven | `GET /api/law/alerts`; console log and App Insights (12 GET 503 in 3 h, median 15.1 s) |
| Why 503 | Proven for the lock timeout (`sql-write-lock-busy` on sibling requests, failed `db.transaction`); the engine constructor as the alert-route lock taker is derived from code, not traced live | Research note |
| Why about 15 s | Proven | `LOCK_WAIT_MS = 15000` in `mssqlstore.BEGIN` |
| Fixed in code without hiding unavailability or changing safety wording | Proven locally | Diff; test that a failed read propagates; handler untouched |
| Focused regression test | Proven | `test_rule_engine_schema_current.py`; fails without the fix |
| Live test as test user on revision with the fix | Unproven | Worker does not deploy; the coordinator deploys and loads a case page |
| Sibling GETs (`/api/assistants`, `/simulation/quality`) no longer 503 | Unproven, out of scope | They still open write transactions |
| Lock holder for more than 15 s identified | Unproven | Needs write-lock holder tracing |
