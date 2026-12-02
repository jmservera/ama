# Issue 2715 research (2026-12-02)

Research disposition: executed. Planning Readiness: Ready.

## Question

Why does the Foundry Monitor view show no agent or model invocation, only a few Gen AI errors, while an estimated cost appears? Is that normal for external agents, or must our telemetry change?

## Evidence (live, resource group ama, read-only, retrieved 2026-12-02 about 14:50 UTC)

* Foundry project `aif-cutover-test-rzsrg/zava-forward-agents` has an `AppInsights` connection to `appi-cutover-test` (workspace `log-cutover-test`).
* The project lists 14 agents, all `kind: external`, each `otel_agent_id` equal to its name (data-plane `agents?api-version=v1`).
* Workspace `AppDependencies`, last 3 days, by `gen_ai.operation.name`:

| Operation | Spans | Success | agent.id and name | provider.name | request.model | response.model | usage tokens | Foundry project tag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| invoke_agent | 1598 | 577 | 1598 | 0 | 1098 | 93 | 65 | 1598 |
| chat | 1498 | 458 | 0 | 1498 | 1176 | 179 | 458 | 1464 |
| invoke_workflow (pre-collector) | 2 | 0 | name only | 0 | 0 | 0 | 0 | 0 |

* Failed chat spans: 992 are `DispatchHeld:authority-unknown`, 4 `authority-expired`, 2 `request-call-limit`, 2 HTTP 429, 3 SQL errors. Only 458 chat spans succeeded.
* Failed invoke_agent spans carry outcomes such as `financial-held`.
* `AppMetrics` holds `gen_ai.invoke_agent.duration`, `gen_ai.client.inference.duration` and the token counters; `AppTraces` is empty.
* A successful chat span has `gen_ai.operation.name=chat`, `gen_ai.provider.name=azure.ai.openai`, request and response model and both token counts, and no prompt content.
* Code: `src/core/.../telemetry.py` emits `invoke_workflow` and `chat` spans over OTLP to a collector. The collector in `infra/modules/containerapps.bicep` rewrites named workflow spans to `invoke_agent <capability>`, sets `gen_ai.agent.id` and the project tag. No Azure OpenAI SDK auto-instrumentation is used; the client is called through our own wrapper.

## Documentation (Microsoft Learn, retrieved 2026-12-02)

* Agent Monitoring Dashboard: reads the Application Insights resource connected to the project; external agents must be registered and send OpenTelemetry traces to that resource ("Monitor agents that run outside Foundry").
* Register external agents: the top-level `invoke_agent` span must carry `gen_ai.agent.id`, matching the registration's `otel_agent_id`. Foundry stores registration metadata only and does not host, proxy or invoke the runtime.
* Application Insights Agent details: built on OpenTelemetry GenAI semantic conventions; offers "Traces with Agent Runs", "Traces with Gen AI Errors", tool and model tiles, token consumption.
* OpenTelemetry GenAI agent spans: `gen_ai.provider.name` is a required attribute of `invoke_agent` spans (specification page could not be fetched here; stated from the semantic conventions as published, unverified in this session).

## Findings

1. The estimated cost is not drawn from our traces. It comes from the Azure OpenAI deployments' own metering on the account, so it can appear with an empty Monitor. Normal for external agents and direct Azure OpenAI calls: the Foundry Agent Service is not in the path.
2. Registration, project connection, agent IDs and project tag are all in place; invocations do reach the connected workspace (577 successful `invoke_agent`, 458 successful `chat` with tokens in 3 days).
3. The visible mix of "only Gen AI errors" matches the data: 63 percent of recent `chat` and 64 percent of `invoke_agent` spans are failures, mostly policy holds (`DispatchHeld:authority-unknown`) raised before any model call, and synthetic demo traffic dominates. Success spans are a minority and may fall outside the selected window.
4. Our gap: `invoke_agent` spans have no `gen_ai.provider.name` (0 of 1598), a required semantic-convention attribute; `chat` spans have it. This is a defect we own and can fix with a closed value.
5. Not fixed here (recorded as follow-ups): policy holds mapped to span error status (changes error semantics and overlaps issues #2708 and #2713 telemetry work); token usage is on `chat` children only, and whether Foundry sums it from children is not verified; the Monitor portal view was not inspected in a browser (needs Foundry portal sign-in, not available to the demo worker).

## Coordination

Worktrees issue-2708-live and issue-2713-live edit `telemetry.py` (`_ANNOTATIONS`, `Observation`, `OperationName`) in different hunks. This change touches only the `operation` function's `invoke_workflow` branch and its tests, to minimise overlap.

## Planning readiness

Ready: one source change (provider attribute on invoke spans), focused unit test, runbook note, research note.
