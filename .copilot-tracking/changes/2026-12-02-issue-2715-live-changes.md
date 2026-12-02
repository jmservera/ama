# Issue 2715 changes (2026-12-02)

Status: implementation complete. Tier FULL (basis: src change); the coordinator owns the complete gate. Refs #2715.

## Files

* `src/core/src/zava_forward/core/telemetry.py`: named `invoke_workflow` spans now carry `gen_ai.provider.name` from the closed provider vocabulary (default `azure.ai.openai`); invalid provider raises for both operations.
* `src/core/tests/test_telemetry.py`: new test for named spans and the closed vocabulary; unnamed spans stay without provider.
* `infra/monitoring-runbooks.md`: one sentence on the attribute.
* `docs/reference/research/issue-2715-foundry-monitor-2026-12-02.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Validation

* `tests.test_telemetry`: 19 tests; the same 2 errors as on the unmodified tree (missing `opentelemetry.exporter.otlp` package in this environment).
* core `test_chat_panel`, `test_diagnostic_logging`, `test_resident_preview`: 127 OK. api `test_resident_aoai`, `test_assistants_dispatch`: 29 OK. agents `test_dispatch`: 19 OK.
* ruff check and format clean; mypy shows 3 errors, all pre-existing (missing OTLP exporter stubs, unused ignore in `device_provision.py`).
* Not run: `rpi-checks.py --all`, hosted CI, deployment.

## Coordination

2708 and 2713 edit other hunks of `telemetry.py` (annotations, `Observation`, `OperationName`); this change edits only the `operation` provider branch. Expect a trivial textual merge.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Check Foundry project and connected Application Insights | Proven | Connection `appicutovertestcm52j5`, 14 external registrations, workspace KQL (research record) |
| Check how code calls models and instruments GenAI | Proven | `telemetry.py`, `containerapps.bicep` collector rewrite |
| Say whether normal for external agents | Proven | Microsoft Learn pages and span counts; cost is deployment metering |
| Fix our telemetry cause redaction-safe with tests | Proven offline | Closed-vocabulary attribute; unit test |
| Fix visible in live Foundry Monitor | Unproven | Not deployed (production change out of scope); portal session unavailable |
| Held-before-model chat spans not shown as Gen AI errors | Unproven, routed | Semantics change; overlaps 2708 and 2713 |
| Token usage on invoke_agent span | Unproven, routed | Foundry aggregation of child usage unverified |
