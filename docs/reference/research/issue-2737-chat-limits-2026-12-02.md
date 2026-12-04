---
title: Issue 2737 employee chat limits and failed live model calls
description: Live App Insights and container log evidence for the failed model calls on the demo API, the caps raised for longer chats with several sub-agents, and per-criterion proof status for issue 2737
ms.date: 2026-12-02
---

Synthetic demo, desktop only, under the owner decisions of 2026-11-18. Refs #2737. The issue body has no tick boxes, so the criteria are read from the owner's brief (C1 to C7 below). Only read-only Azure queries were made (App Insights `appi-cutover-test`, Log Analytics `log-cutover-test`, console logs of `ca-cutover-test-demo-api`). No sign-in secret was read or printed. Nothing was deployed.

## Why the live model calls failed

* `AppDependencies` `chat` spans with `success == false`: 1339 in the window, all with outcome `rejected` (`DispatchHeld`), in bursts of 11 or more (19:42Z to 19:43Z and 22:36Z).
* Console logs show `AI_LIMIT_BREACH reason=authority-unknown` 1375 times and `agent-call skill=funding-evidence`, `assessment-preparation` and `works-resident-coordination` with `calls=0 outcome=failed reason=financial-held`.
* Cause: the background assistant scanners call the model through `Assistants.call`, but only `quality-evidence` and the employee chat had a seeded demo spend authority. Every other capability was held by the ledger before any model call was made, so the "calls" were rejected dispatches with no tokens.
* The employee chat itself (`chat-case-conversation`) succeeded: four calls at 22:11Z to 22:15Z, 2.6k to 4k input tokens.
* Not failures: `chat-withheld` warnings are guard outcomes. A transient `sql-write-lock-busy` at 22:11Z and one 503 on `/api/assistants` are outside this issue.
* The workspace has no `AppTraces` table; traces come from `ContainerAppConsoleLogs`.

## Changes

* `chat_demo_meter.ensure_assistant` seeds the same slotted synthetic authority for every assistant capability under the owner demo override; `Assistants.call` uses it.
* Chat limits: six model calls per question (was 2), agent depth 2 (was 1), 100 questions per thread (was 30). The ledger authority carries the same bounds, so the ledger does not hold a call the panel allows.
* `route_question` returns up to three agents when a question needs them; the general agent consults each once in its own `invoke_agent` span, merges the sections under the agent names and names any agent that gave no usable reply.
* Budget, token, safety and guard checks are unchanged and run on the merged text.

## Per-criterion proof status

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Longer conversations | Proven by unit test | `test_long_conversation_is_allowed_past_thirty_questions`; status test reports 100 |
| C2 Several sub-agents per question | Proven by unit test | `test_question_needing_several_agents_consults_each_once`, routing tests |
| C3 Caps raised, guards kept | Proven by unit test | status and receipt tests, ledger gate test at six calls, partial and total failure tests |
| C4 Telemetry kept | Partly proven | One span per sub-agent and the unchanged single-agent path; live span shape not checked (no deploy) |
| C5 Failed live calls explained | Proven | Queries and counts above |
| C6 Failure cause fixed | Unit-proven only | `test_assistant_capability_is_seeded_so_scanner_calls_are_not_held`; no live effect without a deploy |
| C7 Tests, ruff, local commit | Proven | See the changes record |
