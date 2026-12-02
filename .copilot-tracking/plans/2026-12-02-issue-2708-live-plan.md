---
title: Issue 2708 live plan
ms.date: 2026-12-02
---

Refs #2708. Tier FULL by rule (src code changes); the complete gate stays with the coordinator.

## Phases

* [x] P1 Fix the SQL busy-connection root cause in `src/core/.../mssqlstore.py` `_Conn._run`: drain trailing result sets and close the cursor for statements without a result set; on "busy with results" reset the cursor state and retry the never-started statement once. Also run `_abandon_partial_begin` under the connection guard.
* [x] P2 Add `agent_diagnostics.py` in `src/core`: one bounded record per agent call (skill, question hash and length, source names, tables, rows, outcome, failure reason) written to the span and to one INFO console line from logger `zava_forward.core.agent_call`; values joined with `_`.
* [x] P3 `telemetry.py`: new closed annotation keys and `Observation.rows`/`table_names`; count rows in `_Conn._run`.
* [x] P4 Wire the record into `chat_panel._ask` (finish and the withheld log) and `assistants._execute_claimed`.
* [x] P5 `diagnostic_logging.py` and the 500 handler: pass the new logger at INFO; add SQLSTATE and driver-error class token to `http-error` 500.
* [x] P6 Tests, and the docs: gap list under `docs/reference/research/`, index and log entries; live research note.

Details: [details](../details/2026-12-02-issue-2708-live-details.md). Critique: [critique](./2026-12-02-issue-2708-live-critique.md).
