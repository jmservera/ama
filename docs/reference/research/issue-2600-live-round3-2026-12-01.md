---
title: Issue 2600 priority citation defect and live re-check, round 3 (2026-12-01)
description: The deployed validation_failure code names no_cited_items for priority; the prompt never listed citable labels; local fix and the per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo, resource group `ama`, `ca-cutover-test-demo-api`. Probes ran as the Programme Manager test user in Playwright (Chromium); credentials were read at runtime and never printed. No Azure resource, release, role or setting was changed by this loop. Refs #2600. Follows [round 2](./issue-2600-live-round2-2026-12-01.md).

## Live observations (2026-12-01 19:47 to 20:20 UTC)

* The API stopped answering at about 19:47 (replica `Running`, requests timed out for over 15 minutes, the resident app stayed 200) and recovered on revision `0000290`, image `zava-forward-api:fbb4b1b43`, deployed by the coordinator. The cause of the stall is not established here.
* Priority (POST `/api/ai/priority`, n=5), three calls on `0000290`: HTTP 200, `source: template`, `validated: false`, `validation_failure: no_cited_items`, `release_denied: false`, 355 to 390 completion tokens, `ai_output` null. The round 2 code therefore works live and shows the model is reached but no item survives citation checking (or more than n items return).
* Scripts: `.copilot-tracking/evidence/2026-12-01/issue-2600-live-r3/` (structural output only).

## Defect and change

`Store.ai_priority` sends `_facts` prose to the model but never lists the citable labels that `priority_items` later resolves against `ai_tasks.source_labels` (for example `Stage: Waiting for block programme`). Every text task appends `cite_instruction(sources)`; priority did not, although its system prompt says to copy cites "exactly from that case's citable facts". The change adds `ai_tasks.priority_cite_instruction`, appended to the user prompt at the call site. `PROMPTS` and `CITATION_RULE` are untouched, so `prompt_version` and the provisioned release record stay valid; no validation, critical-miss or withheld-value rule changes, and the labels are the role-filtered ones already used elsewhere. Test: `src/core/tests/test_priority_validation_failure.py`.

Open points: this is the strongest hypothesis, not a proven cause (the number of items returned and dropped is not recorded for rejected runs). The block adds up to 14 labels per case to a prompt that already carried about 5800 tokens, so cost rises. Live effect needs a deployment, which is outside this loop.

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Dispatch proven; model text shown for 2 of 4 | funding_draft and read_document publish model text (earlier notes); priority dispatches (390 completion tokens) but fails citation validation until the fix is deployed; briefing is withheld for the Programme Manager session. Coordinator-role briefing unproven: no such credential |
| Role decision recorded | Proven | Programme Manager not added to `briefing` or `read_document`; see the earlier notes |
| Read with AI reaches the model | Proven | Post-deploy note: 237 tokens, `source: ai`, validated, `synthetic_safe` fixture |
| Spans visible in appi-cutover-test | Proven in round 2 | `AppDependencies` 1601 and `AppRequests` 552 in 30 minutes; not re-queried this round |

Unproven, with reason: priority success after the fix (needs deployment); Coordinator, Grants or Quality session behaviour (no credential); hosted CI for the exact head (local commit only).
