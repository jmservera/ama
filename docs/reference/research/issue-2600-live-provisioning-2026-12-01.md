---
title: Issue 2600 live provisioning, quarantine defect and spans (2026-12-01)
description: Live evidence that the four legacy AI tasks are released and dispatch, why their results still show templates, the code fix and the per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo, resource group `ama`, `ca-cutover-test-demo-api` revision `--0000269` (image `e96ed4432`, `src/` identical to this branch base). Probes ran as the Programme Manager test user through Playwright; credentials were read at runtime and never printed. Refs #2600. Supersedes the open points of [the 2026-11-30 note](./issue-2600-release-records-live-2026-11-30.md).

## Findings

* Release records exist. `/api/assistants` lists `priority` and `funding_draft` with release version `demo-2600-2026-11-30`; the briefing and read-document responses carry release ids of the same version. They predate this loop and are not written by the repository builder (`demo-<task>-v1`), so their named approver and approval id are not visible through the API. This loop wrote no release row.
* All four tasks dispatch (usage returned by the model): priority 6168 tokens, funding_draft 704, briefing about 1400 to 1500, read_document 248.
* Results still show templates. For funding_draft, briefing and read_document the reason is `late result quarantined after a suspension or restart`. Live `/api/continuity` holds an open all-scope suspension recorded 2026-11-18 ("Demo probe: negative test"). The owner override `ZF_DEMO_AI_SUSPENSION_OVERRIDE` lifted the hold at dispatch only; `continuity_publish` still treated the open suspension as a reason to quarantine, so the paid result was discarded.
* Priority is different: `model output failed validation` with a release in force (`release_denied` false). This is a model-output quality issue and is left open.
* Fixture: `demo-assessment-ZF-2025-0031.txt` (synthetic text, no personal data, `ai_derivative` `synthetic_safe`) was uploaded to ZF-2025-0031 and read; the model was reached (248 tokens) and the result was quarantined for the same reason.
* Spans, `log-cutover-test` at 2026-12-01 00:38 UTC (last 30 minutes): AppRequests 1510, AppDependencies 2081, role `zava-forward-api`; dependency names include `invoke_agent briefing` 14, `invoke_agent priority` 3, `invoke_agent funding-draft` 3, `invoke_agent read-document` 2 and `chat` 21. Names carry no content.

## Role decision

Unchanged: the Programme Manager is not added to `briefing` or `read_document` in `ai_registry.py`. In the demo those legacy tasks dispatched for the Programme Manager session without a registry change, widening would change `permission_version` and revoke the released records, and no Coordinator session exists (the second test account is not mapped to a staff role). The owner can reverse this at the cost of new releases.

## Code change

`continuity_publish` now skips the active-suspension quarantine only when `demo_owner_override()` holds (exact variable value and demo profile). An epoch change still quarantines, the suspension record stays open and visible, and without the override behaviour is unchanged. Test: `test_demo_owner_override.py`.

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Proven | Usage tokens per task above; releases in force. Dispatch works; displayed AI text additionally needs the fix deployed (priority also fails output validation) |
| Role decision recorded | Proven | This note and the runbook row |
| Read with AI reaches the model | Proven for dispatch | 248 tokens, `synthetic_safe` fixture; AI text shown after the fix is deployed (unproven live) |
| Spans visible in appi-cutover-test | Proven | Counts and span names above |

Not done: deploying the fix (needs the full-tier gate and concurrent-deploy checks the brief reserves to the coordinator), regenerating the capstone speaker script (the runbook row changed; run `Invoke-Capstone.ps1 -Action Build` after the deploy proof), and ending the 2026-11-18 probe suspension (needs a restart authority and is a drill).
