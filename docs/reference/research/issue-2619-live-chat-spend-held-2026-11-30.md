---
title: Issue 2619 live chat spend-held diagnosis and fix
description: Real DispatchHeld reason read from live SQL, the validator fix, the deployed api revision and the live chat proof
ms.date: 2026-11-30
---

## Summary

Live chat on ZF-2025-0218 answered with rules only and the demo AI usage limit warning after one question. The real hold was not `meter-capacity-reached`. It was `meter-evidence-invalid`: the newest `alert` event in the `ai-consumption` partition carried a `trace_context` key that `Consumption._read` did not allow, so every later reservation raised `DispatchHeld("meter-evidence-invalid")`, which chat maps to `spend-held`.

## Live evidence (2026-11-30, resource group `ama`)

Method: a throwaway container apps job `job-tmp-2619-diag` in `cae-cutover-test-demo`, using the live api image (the orchestrator image `e3b290bf` predates `ai_consumption`), the user-assigned SQL identity and read-only queries. The job printed aggregates only and was deleted afterwards (list readback empty).

| Check | Observed |
| --- | --- |
| Partition rows | 3674 of `MAX_EVENTS` 10000 (capacity excluded); 41343 rows over all partitions |
| Kinds | alert 1478, price 110, authority 99, reserved 667, completed 662, output 658 |
| Rows failing the shape check | 1: the newest row (3674 of 3674), kind `alert`, reason `authority-unknown`, one extra key `trace_context`, no missing key |
| Source of the key | `Assistants.event()` adds `trace_context` (trace_id, span_id) when telemetry correlation exists |

## Fix

* `ai_consumption._event_shape_valid`: any event kind may carry one `trace_context` with exactly `trace_id` (32 lowercase hex) and `span_id` (16 lowercase hex). Every other extra key, a malformed context or a free-text context still raises `meter-evidence-invalid`. The append-only row is untouched and reconciliation still reads every row.
* The chat note now shows `Hold reason: <code>.` for `spend-held`, only when the code is in `ai_consumption.HOLD_REASONS`; free text from the envelope is dropped.
* `ZF_ASSIST` limits and tracing were not changed.

## Deployment and live verification

* Local `docker build -f src/api/Dockerfile src`, push by the documented local-build route inside a trapped registry window (exports and public access on, one IP rule, then removed; readback Disabled, Deny, no rules, exports disabled): `zava-forward-api:fix2619a`, digest `sha256:c9ad897e0a292df5aca242b5e59aa8a79560d3f849ae06cf838fe9c04cfa5b47`.
* `az containerapp update` on `ca-cutover-test-demo-api`: revision `--0000254` Healthy at 100 percent (previous `--0000253`, image `9a798ddb3`).
* Playwright probe [live_chat.py](./issue-2619-live-chat-spend-held-2026-11-30/scripts/live_chat.py) (sign-in read at runtime, not printed): the one question on ZF-2025-0218 returned status 200 with `provider_outcome` `returned` and `model_calls` 1, so the reservation passed; record [live-chat.json](./issue-2619-live-chat-spend-held-2026-11-30/live-chat.json), screenshot [01-signed-in.png](./issue-2619-live-chat-spend-held-2026-11-30/screens/01-signed-in.png). The reply was the recorded-rules answer because the guard found wording unsupported by cited sources, a separate and normal outcome.

## Criteria

The issue has no ticked list; its goals are treated as criteria.

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find the real hold reason live | Proven | Job output above: `meter-evidence-invalid` (validator rejects `trace_context`) |
| Fix without weakening audit reconciliation | Proven for the validator | Bounded shape, other extras still rejected; unit tests; no row deleted |
| Chat note shows the real reason | Proven by tests only | `test_spend_held_note_shows_only_a_known_hold_reason`; not shown live because the hold no longer occurs |
| Deploy the api and verify one live chat question | Proven | Revision `--0000254`, live probe `model_calls` 1, `returned` |
| No limit or tracing change | Proven | Diff touches only validator, chat adapter and panel |

## Open items

* Partition volume: 1478 alerts, of which 1035 `authority-unknown` and 253 `liability-unknown`, are workflow-only history that will drive the partition towards 10000 later; compaction or alert de-duplication is a follow-up that must keep reconciliation (not done here).
* The orchestrator image is stale for ledger diagnostics; rebuild is a separate task.
