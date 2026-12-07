# Changes: issue 2952 (demo, local only)

Tier: FULL (src changed); coordinator owns the full gate. Run here: targeted core and api tests (138 and 129 OK), ruff clean, mypy shows only 3 pre-existing errors (opentelemetry stubs, device_provision).

Files: src/core ai_consumption.py, chat_panel.py; tests in core test_ai_consumption.py, test_chat_panel.py and api test_ai_consumption_api.py.

Note: the source edits were made before the implement-start witness call; they were stashed while the witness ran and restored after.

Issue #2952 does not exist on GitHub, so the criteria are derived from the goal text.

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Profile the latency | Proven | App Insights: model chat span 3-5.4 s; delay is untraced time before and after the model, tied to 15 s SQL lock timeouts and 5-43 s single-row GETs queued behind shared-connection transactions. Local ledger ops cost about 0.1 s at 32k rows, so the ledger scan alone does not explain it |
| C2 Fix the latency cause | Unproven | Lock-free dispatch_check rejected by critique (MSSQL READ COMMITTED and _cache_lock risk, cannot be validated here); deferred |
| C3 Under 10 s live | Unproven | No deployment authorised or made; no live rerun |
| C4 Profile the 400 | Proven (mechanism) | ValueError "Output attribution is immutable." from Consumption.output escapes publish_output and fails the answer save. Exact live trigger not provable: no exception row for the failing request |
| C5 Fix the 400 | Proven by tests | AttributionConflict, publish_output returns a conflict, root-scoped chat output id, delivered answer kept |
| C6 Regression test and local commit | Proven | New tests plus updated assertions; local commit, not pushed |
