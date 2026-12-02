---
title: Issue 2708 live research
ms.date: 2026-12-02
---

Refs #2708. Synthetic demo, desktop only. Research disposition: executed. Planning Readiness: Ready.

## Evidence (live app ca-cutover-test-demo-api, revision 0000302, image ae8c042cb)

* Log Analytics `ContainerAppConsoleLogs` (workspace log-cutover-test): `http-error POST /api/chat/threads/<id>/ask status=500 exc=OperationalError at=exceptions.py:583:raise_exception response_started=False cause=other`. The `at=` frame is the driver's own raise site, so the log names no statement, SQLSTATE or message.
* Live reproduction with the test user (read at runtime, not printed): `docs/reference/research/issue-2708-live-2026-12-02/probe_live.py` asked assessment-preparation three questions on each of ZF-2025-0148, ZF-2025-0031, ZF-2025-0001. Seven of nine returned 200; ZF-2025-0031 asks 2 and 3 returned 500 with the generic "unexpected error" body; one ZF-2025-0001 ask was withheld (evidence fields invalid).
* `AppDependencies` (same workspace) holds the span attributes the console log drops: `exception.message = "General error; Connection is busy with results for another command"`, `exception.type = OperationalError`, `zf.error.branch = mssqlstore.py:242:_run`, `otel.status_description = OperationalError:sql_error`, on `invoke_agent employee-assistant` (3 spans), `invoke_workflow assessment-preparation` (2), `invoke_workflow stock-prioritisation` (1) and `db.transaction` (11 spans, the BEGIN batch) from 2026-12-02 10:04 to 14:15. Line 242 is `cur.execute(...)`.
* The same message hit the background assistant scan ("Retrofit assistant scan failed ... OperationalError cause=other sqlstate=none") within a second of chat failures (13:46, 14:13), so one shared SQL connection is shared by request and worker threads.

## Root cause

The mssql store runs every statement on one shared `_Conn`. `_Conn._run` returns a write statement's cursor as soon as `cur.description is None`, leaving any further result sets (trigger or batch row counts) unconsumed, and keeps the cursor object alive. The next statement on that connection, from whichever thread, raises ODBC "Connection is busy with results for another command" (HY000, a driver OperationalError). `_run` treats only link-loss text as retryable, so the error is not retried; the ask POST is not retry-safe, so the API returns the generic 500. The failing statement is the victim of an earlier statement, which is why one case fails repeatedly and others do not.

Confidence: high for the shared-connection busy error (message, branch and thread overlap observed live); medium for the exact leftover result set producer (the live container refused `az containerapp exec`, 404 on the exec websocket, so the capture script `capture_failure.py` could not run). The fix does not depend on identifying the producer: it drains and closes every cursor and retries the never-started statement once.

## Second live finding (not a chat fault)

Since revision 0000302 (13:45Z) 357 background `invoke_agent assessment-preparation` spans, 360 funding-evidence and 91 works-resident-coordination spans end `ProposalFailed:financial-held`, alongside a flood of `AI_LIMIT_BREACH reason=authority-unknown route=workflow-only` console lines. This is the AI spend authority hold on background proposals. It is a spend control; it is recorded as a gap and routed, not changed.

## Telemetry audit (code)

* `diagnostic_logging.py` keeps numbers, booleans and token strings; the 500 handler (`server.py` `_handle_error`) logs type, raising frame and a two-value cause but not the SQLSTATE or the driver message class that the span carries.
* `chat_panel.py`: `chat-withheld skill=%s reason=%s` has no question hash, length, source count or tables. The chat span carries `zf.chat.skill`, `zf.sources.count`, `zf.sources` (names) and `db.collection.names`, but no question hash or length, no row counts and no failure reason on non-error outcomes. The turn audit row (`chat.turn`) stores the receipt, not the skill or question hash.
* `assistants.py`: the `invoke_agent` span records outcome and `ProposalFailed:<outcome>` only; no capability input size, hash, tables or row counts.
* `mssqlstore._Conn` records tables (`record_sql`) but never rows returned.

## Acceptance criteria (issue has no checkboxes; prose criteria)

| ID | Criterion | Live evidence status |
| --- | --- | --- |
| C1 | Root cause of the assessment-preparation failure fixed | Reproduced live; fix is code and tests; live fix unproven (no deploy permitted) |
| C2 | Each agent call logs skill, question id or hash and length, tool or table names, row counts, outcome and failure reason | Gap proven live (absent in console and spans); fix in code and tests |
| C3 | Telemetry gap list documented | Doc in docs/reference |
| C4 | Tests | Unit tests |
