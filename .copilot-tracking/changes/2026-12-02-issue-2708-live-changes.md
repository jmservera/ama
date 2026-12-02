---
title: Issue 2708 live changes record
ms.date: 2026-12-02
---

Refs #2708. Tier FULL classification: `src` code changed. No complete gate (`rpi-checks.py --all`) was run, per the brief; hosted CI and independent exact-head review remain required. Not pushed.

## Changes

* `src/core/.../mssqlstore.py`: `_Conn._run` drains trailing results (at most 8) and closes the cursor of a statement without rows, repeats a "busy with results" refusal once, counts rows; `_abandon_partial_begin` takes the connection guard; new `is_link_busy`.
* `src/core/.../telemetry.py`: annotation keys `question_hash`, `question_chars`, `rows_read`, `failure_reason`; `Observation.rows`, `table_names`, `row_total`; `record_rows`.
* `src/core/.../agent_diagnostics.py` (new): one record per agent call, written to the spans and one `agent-call` INFO line.
* `src/core/.../chat_panel.py`, `assistants.py`: call the record per chat answer and per background proposal.
* `src/core/.../diagnostic_logging.py`: logger `zava_forward.core.agent_call` kept at INFO.
* `src/api/.../server.py`: 500 log gains `sqlstate=` and cause `sql-link-busy`.
* Tests: `test_mssql_busy_connection.py`, `test_agent_diagnostics.py`.
* Docs: `docs/reference/research/issue-2708-live-2026-12-02.md` (with probe and capture scripts), index and log entries.

## Validation

* New tests pass; `test_mssql_startup_lock.py` still passes.
* Full `src/core` suite: 4571 run, 57 failures and errors. The same 57 (`test_device_registry_azure`, `test_discovery_assistant_demo`, `test_telemetry`, caused by missing Azure SDK, OpenTelemetry exporter and installed package) fail identically on the untouched base.
* `src/api`: `test_error_logging` and `test_assistants` pass (205 run, 74 skipped).
* `ruff check` clean; `ruff format --isolated --line-length 100` applied to new files; `mypy` in `src/core` shows only 3 base errors (missing OpenTelemetry exporter stubs, an unused ignore); `src/api` mypy clean.
* Not done: a live check of the fix (no deploy permitted); an executable proof of the `server.py` log fields (no test added).

## Per-criterion status

| ID | Criterion | Status | Evidence |
| --- | --- | --- | --- |
| C1 | Root cause fixed | Unproven live; proven in code and unit tests | Live 500s and span message in the research note; `test_mssql_busy_connection.py`; live app still on revision 0000302 |
| C2 | Per-call diagnostics | Gap proven live; fix proven by tests only | `test_agent_diagnostics.py`; no deploy |
| C3 | Gap list documented | Proven | `docs/reference/research/issue-2708-live-2026-12-02.md`, index and log |
| C4 | Focused tests | Proven | Two new test files |
