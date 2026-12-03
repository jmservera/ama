---
title: Issue 2736 alert 503 review
ms.date: 2026-12-03
---

Review executed once on the final diff (`rule_engine.py`, two test files). Outcome: conformant with follow-ups.

## Checks

* Behaviour: the early return only applies on SQL Server with a current schema; SQLite and every missing or wrong-kind schema keep the original locked path. Real SQL failures still raise and reach the unchanged 503 handler, so unavailability is not hidden and no safety wording moved.
* Tests: three new cases (two fail without the fix) and one stub update in `test_rule_engine.py`; 62 core tests, ruff and format clean; mypy unchanged from baseline.
* Evidence honesty: the root cause is proven to the SQL write lock; that the engine constructor is the alert-route lock taker is code-derived. Live proof is unproven and routed to the coordinator.

## Follow-ups

1. Deploy, load a case page as the test user, and confirm no `GET /api/law/alerts` 503 (App Insights and the UI text).
2. Stop read-only `GET /api/assistants` and `/simulation/quality` from opening write transactions, or cap their wait with `write_wait`.
3. Identify the writer that holds the lock for more than 15 s (proposals listing 17 to 34 s).
