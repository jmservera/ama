---
name: ama-telemetry-triage
description: Diagnose missing or odd Zava Forward traces in App Insights and Foundry before changing code. Use when a chat, agent or db span seems to have disappeared on the demo.
---

## Check in this order

1. Read the live revision first: `az containerapp revision list -n ca-cutover-test-demo-api -g ama`.
   Every deploy replaces the revision and restarts the `otel-collector` sidecar, and the app
   scales to zero (`minReplicas` 0). Spans sent around that moment can be lost, and a chat
   asked in the first minutes after a deploy may show nothing. Wait for `Healthy`, ask again.
2. Query the Log Analytics workspace (id in `/tmp/w`) with `AppDependencies`, `AppRequests`.
   Do not name a KQL column `last` or `latest`; use `ts`. Durations are `DurationMs` strings.
3. Take one chat's `OperationId` and list every span. A healthy chat shows `POST`,
   `invoke_agent employee-assistant`, `reference.read`, `db.transaction`, `chat`.
4. Only then look at the collector log (`--container otel-collector`, `--tail` at most 300).

## Known causes

* Deploy or scale-to-zero gap: spans missing for a few minutes, nothing wrong in the code.
* Background agent tasks flood the workspace: about 600 `publish agent-tasks` and 7000
  `reference.read` root spans in 20 minutes (`assistants.py` grounds every task). They hide
  chat traces in lists that are sorted by time; filter on `invoke_agent employee-assistant`
  or on `gen_ai.conversation.id`.
* Span names: native `invoke_agent <capability>` since PR #2726. Before it, the collector
  rewrite stopped applying after revision 307, so Foundry saw `invoke_workflow`.
* Array attributes may be dropped by the exporter; table names are also sent as the string
  `zf.db.tables` (PR #2729).
* `gen_ai.conversation.id` is inherited by child spans since PR #2729.
* Agent spans sum the tokens and take the model and provider of every enclosed `chat` span
  (issue 2708). `zf.model.kind=none` on an agent span means no model was called, for example a
  gap-check that abstained; a bare `azure.ai.openai` provider is only the start-time default.
* `general` chats now have their own `invoke_agent general` span.
* Briefing facts come from the in-memory store, so `db.transaction` shows only `assistant_events`.
  `Ai.run` tasks record hash, length, tables and a reason code but never prompt text, because
  briefing prompts hold resident names. Gap-check content is fixed text under `ZF_TRACE_CONTENT=1`.
* When testing from a worktree, set `PYTHONPATH=src:tests:../agents/src:../agents/tests`; the
  installed package points at the main checkout.

## Rules

* Prove the gap in App Insights before editing telemetry code; say what was and was not seen.
* Never deploy twice in a short window while diagnosing; each deploy creates the gap.
* Foundry Monitor reads the same data with its own lag; allow 15 minutes before concluding.
