---
title: Issue 2715 Foundry Monitor shows no agent or model invocations
description: Why the Foundry Monitor view looks empty or error-only for external agents, live evidence, one telemetry fix and a per-criterion table
ms.date: 2026-12-02
---

Refs #2715. Synthetic demo only. Read-only Azure queries on resource group `ama`; no resource created or changed. Raw method and counts are in the RPI research record (`.copilot-tracking/research/2026-12-02-issue-2715-live-research.md`).

## Answer

Mostly expected for external agents, with one defect of ours.

* The project is connected to `appi-cutover-test` and lists 14 external agents whose `otel_agent_id` equals each agent name. Microsoft Learn (Agent Monitoring Dashboard; Register external agents, retrieved 2026-12-02) says the dashboard reads the connected Application Insights, and external agents are matched by `gen_ai.agent.id` on `invoke_agent` spans.
* In the last 3 days the workspace holds 1598 `invoke_agent` spans (577 successful) and 1498 `chat` spans (458 successful, all with token counts). Failures are mostly policy holds such as `DispatchHeld:authority-unknown` (992 chat spans) raised before a model call. A view dominated by Gen AI errors is consistent with that mix.
* The estimated cost comes from the Azure OpenAI deployment metering, not from our traces, so it appears whatever the Monitor shows. Foundry Agent Service is not in the call path for external agents.
* Defect: `invoke_agent` spans carried no `gen_ai.provider.name` (0 of 1598), a required attribute in the OpenTelemetry GenAI conventions. Fixed in `telemetry.py`: named workflow spans now carry the closed value `azure.ai.openai`.

## Per-criterion table

The issue lists no tick-box criteria; the table uses the owner's request.

| Criterion | Status | Evidence |
| --- | --- | --- |
| Check project and connected Application Insights | Proven | Connection, 14 registrations, KQL counts above |
| Check how code calls models and emits GenAI telemetry | Proven | `telemetry.py`, collector rewrite in `containerapps.bicep` |
| State whether this is normal for external agents | Proven (docs and data) | Learn pages above; cost metering is separate |
| Fix a telemetry cause redaction-safe with tests | Proven offline | Closed-vocabulary attribute, test in `test_telemetry.py` |
| Fixed behaviour visible in the live Foundry portal | Unproven | Needs an image release and a Foundry portal session; not deployed |
| Held-before-model chat spans not counted as Gen AI errors | Unproven, routed | Changes error semantics and overlaps #2708 and #2713 |
| Token usage on the `invoke_agent` span | Unproven, routed | Whether Foundry sums child usage is unverified |
