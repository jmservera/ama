---
title: Issue 2737 live latency baseline and fix
description: Live baseline of multi-agent chat reply time on revision 0000325, the start-budget fix, and the per-criterion proof table
ms.date: 2026-12-03
---

Refs #2737. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime and never printed. Nothing was deployed or changed in Azure. This note follows the [r324 verify](./issue-2737-live-verify-r324-2026-12-03.md) and the [first chat-limits note](./issue-2737-chat-limits-2026-12-02.md).

## Finding

A ledger reservation covers one provider call. When it settles 40 s or more after it was taken, the ledger records `liability-unknown` and holds the model for the 15 minute slot. A live baseline on revision `ca-cutover-test-demo-api--0000325` (8 multi-agent questions as the test user) gave reply times of 27.7 to 86.4 s. The model call itself took about 1 s. The time went to three `db.transaction` spans per call, 3.7 to 5.5 s each when the SQL database was busy and 0.5 to 0.8 s when quiet. The slow spans, not the model, push a sub-agent call past 40 s. Samples: [baseline-325-samples.json](./2026-12-03-issue-2737-live-latency/baseline-325-samples.json); traces: [kql-slow-multi-agent-traces.txt](./2026-12-03-issue-2737-live-latency/kql-slow-multi-agent-traces.txt).

The r324 `reference-contract` withhold on ZF-2025-0122 (empty reply) was not reproduced in 8 samples. Raw sub-agent text is not logged, so the cause stays unproven.

## Change

In `chat_panel.py`:

* No further sub-agent call or typed repair call starts once 20 s of the question have elapsed (`MODEL_START_BUDGET_SECONDS`). The first agent always runs. Skipped agents are named in the reply and the receipt.
* When every consulted sub-agent returns an empty or invalid answer, the withheld text now ends with "No usable reply from: <agent names>."
* The isolation-withheld and unsupported-claims gates and `ai_prompts.py` are unchanged.

Tests in `src/api/tests/test_chat_panel.py`: one for empty answers from all sub-agents, one with a patched clock for the start budget. Results: `test_chat_panel` 86 tests OK; `test_reference_grounding` 42 tests OK; ruff check and format check clean. `mypy` in `src/core` reports 3 errors that are identical without this change (missing OpenTelemetry stubs and an unused ignore).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Longer conversations | Unproven live | Cap proven by unit tests only; 30 or more live questions not asked, as each multi-agent question takes 28 to 86 s |
| C2 Several sub-agents per question | Proven | All baseline samples returned merged replies under several agent names |
| C3 Caps raised, guards kept | Proven by unit tests | Gate tests unchanged and passing; the new budget only stops later calls |
| C4 Telemetry kept | Proven | Spans in the KQL file; the change adds no span removal |
| C5 Failed live calls explained | Proven | `liability-unknown` follows SQL ledger latency, shown above |
| C6 Failure cause fixed live | Unproven live | The fix needs a deployment, which is not allowed for this task; unit-proven only |
| C7 Tests, ruff, local commit | Proven | Results above; local commit, not pushed |
| Follow-up 1 reply inside 40 s | Unit-proven, live unproven | Start-budget test; first call can still exceed 40 s if one SQL transaction stalls |
| Follow-up 2 name empty-answer agents | Unit-proven, live unproven | Empty-answer test |

## Follow-ups

* Cut the three SQL transactions per ledger call (for example make `dispatch_check` a read). This touches financial controls and needs its own review.
* Log the length and class of each empty sub-agent answer, without content, to find the 0122 cause.
* Deploy and re-measure live after owner approval.
