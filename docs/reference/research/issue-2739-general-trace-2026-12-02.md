---
title: Issue 2739 General-agent trace identity lost in App Insights
description: Evidence that chat agent spans lose gen_ai.agent.*, operation and model attributes because of a 16-attribute span cap, with live probe results
ms.date: 2026-12-02
---

Scope: issue #2739, live demo `ca-cutover-test-demo-api` revision `0000312` (image `64b022a7f`), workspace `log-cutover-test`, resource group `ama`. Synthetic demo, desktop only. No credentials were printed.

## Findings

| Id | Finding | Evidence |
| --- | --- | --- |
| F1 | General chats are not missing. `invoke_agent employee-assistant`, `invoke_agent general`, `chat`, `reference.read` and `db.transaction` spans exist for traces `4cb592f1`, `afa43229`, `c67145a7` (22:11 to 22:15Z) | `AppDependencies` by `OperationId` |
| F2 | Those spans have lost their identity: no `gen_ai.agent.id`, `gen_ai.agent.name`, `gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.response.id`, `gen_ai.conversation.id`. Tokens, provider and `zf.*` keys survive. Foundry matches agents on the lost keys, so the chat does not appear as an agent run | Properties key lists; `AppGenAIContent.AgentName/AgentId` empty for the same spans |
| F3 | Pattern: every content-bearing chat agent span since 16:57Z lacks them (20 spans); the 93 content spans up to 14:42Z and all background-task agent spans keep them | Summary by presence of `gen_ai.input.messages` and `gen_ai.agent.name` |
| F4 | Cause: `telemetry.py` builds the tracer with `SpanLimits(max_attributes=16)`. The Python SDK evicts the OLDEST attribute when a span is full; the identity keys are set at span start, so they are evicted first. Chat spans accumulate more than 16 keys (content, tokens, tables, rows, conversation, user, outcome and model keys), background spans do not | Local reproduction with the same SDK limits; probe below |
| F5 | The Azure pipeline is not at fault. A throwaway container app (`ca-probe-2739`, same environment, api identity, same collector config) sent seven content-bearing `invoke_agent` spans with the live attribute set; all kept `AgentName`/`AgentId` in `AppGenAIContent` and in `Properties` | Probe query, app deleted afterwards |
| F6 | Secondary: general abstain/withheld replies call `model_call("none")` after the model ran, so the agent span says `zf.model.kind=none` although the `chat` span is `generative` with 3966 input and 7 output tokens | Span `afa43229`: agent `none`, chat `generative` |
| F7 | Test fixture `capture_telemetry` builds its provider without the production span limits, so existing tests passed | `src/core/tests/telemetry_support.py` |
| F8 | 18 `chat` spans are `rejected` (error status) in the last hour, from background tasks held before the model (`financial-held`); not a General-chat fault | `AppDependencies` `Success == false` |

## Out of scope for the demo

* Foundry portal view: not driven (no portal session); `AppGenAIContent` and `AppDependencies` are the evidence.
* Fix on the live revision: not deployed (an unmerged branch must not replace the demo image; see the changes record).

## Fix and local proof

* `telemetry.py`: `MAX_SPAN_ATTRIBUTES = 64` replaces the limit of 16, so identity keys set at span start are no longer evicted. `Observation.model_call` no longer lets a later `none` or `rule` call overwrite a recorded `generative` or `decision` model kind.
* `telemetry_support.py` now builds the test provider with the production limit. New tests: `test_span_identity_survives_a_crowded_span`, `test_no_model_reply_does_not_hide_a_recorded_model_call` and `test_general_agent_spans_keep_identity_under_production_span_limit`.
* Results: `src/core` `test_telemetry` and `test_chat_panel` pass except two pre-existing OTLP exporter import errors; the `src/agents` suite has the same 13 failures before and after; ruff check and format pass; mypy reports the same 12 pre-existing errors.

## Live verification after merge (unproven here)

```kusto
AppDependencies
| where Name == "invoke_agent general" and TimeGenerated > ago(1h)
| project TimeGenerated, OperationId, Properties
```

Expect `gen_ai.agent.name`, `gen_ai.agent.id`, `gen_ai.request.model`, token counts and `zf.model.kind=generative`. Repeat for `invoke_agent gap-check`, which already keeps its identity (no model by design).
