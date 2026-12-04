---
title: Issue 2600 priority validation class and live re-check, round 2 (2026-12-01)
description: Live re-check on revision 0000284, why the priority rejection cannot be explained, the content-free validation_failure code added locally, and the per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo, resource group `ama`, `ca-cutover-test-demo-api`. Probes ran as the Programme Manager test user in Playwright (Chromium); credentials were read at runtime and never printed. No Azure resource, release, role or setting was changed. Refs #2600. Follows [the post-deploy note](./issue-2600-live-postdeploy-2026-12-01.md).

## Live observations (2026-12-01 15:38 to 15:41 UTC)

* Revision: latest and latest ready both `0000284`, image `zava-forward-api:bf9d28f07`, Healthy.
* Spans (`log-cutover-test`, last 30 minutes): `AppDependencies` 1601, `AppRequests` 552, role `zava-forward-api`; `invoke_agent priority` present. Names carry no content.
* Priority (POST `/api/ai/priority`, n=5): HTTP 200, `source: template`, `validated: false`, `fallback_reason: model output failed validation`, `release_denied: false`. Usage 5806 prompt and 364 completion tokens, so the model returned text. `ai_output` was null: `Store.ai_priority` withholds the raw text when it matches the forbidden pattern or a withheld value. The record held one open-safety case (`ZF-2025-0331`, deterministic rank 5).

## Defect and change

The record gave no way to tell a shape, citation, critical-miss, forbidden-term or withheld-value rejection apart, so the earlier "cause unproven" could not be closed even with the raw text withheld. The local change adds `ai_tasks.PRIORITY_FAILURE_CODES` and a `validation_failure` field on the priority record with a fixed vocabulary (`not_json`, `not_list_of_objects`, `unknown_or_duplicate_case`, `missing_reason`, `no_cited_items`, `critical_miss`, `withheld_value`, `forbidden_term`, `empty_output`). No model text, ids or values are stored and no validation rule or privacy control is weakened. Test: `src/core/tests/test_priority_validation_failure.py`. The change is not deployed, so the live cause remains unobserved until the next release.

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Proven for dispatch; model text shown for 2 of 4 | funding_draft and read_document publish model text (previous note); priority dispatches (364 completion tokens today) but fails output validation; briefing is withheld for the Programme Manager session. Coordinator-role briefing unproven: no such session exists |
| Role decision recorded | Proven | Unchanged: Programme Manager is not added to `briefing` or `read_document`; see the earlier notes and the runbook row |
| Read with AI reaches the model | Proven | Previous note: 237 tokens, `source: ai`, validated, `synthetic_safe` fixture |
| Spans visible in appi-cutover-test | Proven | Counts above |

Unproven, with reason: priority rejection class (needs the new code deployed; deployment is outside this loop); Coordinator, Grants or Quality session behaviour (no such credential); hosted CI for the exact head (local commit only).
