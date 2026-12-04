---
title: Issue 2708 live phase details
ms.date: 2026-12-02
---

* P1 `_run`: after `cur.execute`, when `description is None` call a bounded `nextset()` drain (max 8 sets), swallowing only the drain loop's driver errors after the first statement already succeeded; close the cursor. Catch the busy error by text `busy with results`; mark attempt retryable, close cursor, retry once (statement never started, safe inside a transaction). Keep `cur` on `_Cursor` because `lawstore` reads `cur.cur.description` for result statements.
* P2 Hash: first 16 hex of sha256 of the masked question; length in characters of the masked question. Source and table names are filtered to token-safe identifiers, at most 20 sources, 16 tables. Reason codes are closed-vocabulary `[a-z0-9-]`.
* P3 `_ANNOTATIONS` adds `question_hash` (hex), `question_chars`, `rows_read`, `failure_reason` (code), `tables_read` stays via `db.collection.names`.
* P4 Chat: record at `finish` with outcome kind and `receipt["withhold_reason"]`/provider outcome; assistants: record at completion with capability, hash of the built prompt, outcome.
* P6 Tests: `test_agent_diagnostics.py` (record content, no case text leaks through the redactor, joined tokens survive), `test_mssql_busy_connection.py` (fake driver: busy retry succeeds, drain happens, second busy raises, in-transaction retry).
