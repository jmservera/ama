---
title: Issue 2600 post-deploy live re-check (2026-12-01)
description: Live evidence after the quarantine fix reached the demo app, with a per-criterion table for the four legacy AI tasks, Read with AI, the role decision and spans
ms.date: 2026-12-01
---

Scope: synthetic desktop demo, resource group `ama`, `ca-cutover-test-demo-api` revision `ca-cutover-test-demo-api--0000271` (image `zava-forward-api:19914ab7b`, latest and latest ready both `0000271` at 01:27 UTC after a rollout from `0000270` that was observed before any probe). Probes ran as the Programme Manager test user in Playwright (Chromium); credentials were read at runtime and never printed. No Azure resource, release row, role or setting was changed in this loop. Refs #2600. Follows [the 2026-12-01 provisioning note](./issue-2600-live-provisioning-2026-12-01.md), which recorded the quarantine defect and an undeployed fix.

## Why no new release rows

The earlier loop found four releases in force (`demo-2600-2026-11-30`). A second set would supersede them without adding evidence, so none was written. A local in-memory run of `demo_release.provision` for the same build bindings passed live admission for all four tasks (record kept in the changes record), which shows the repository builder agrees with the admission check.

## Observations (2026-12-01 01:28 to 01:34 UTC)

| Call | HTTP | Origin and label | Usage |
|---|---|---|---|
| Draft application with AI, ZF-2025-0031 | 200 | `source: ai`, model `standard`, `validated: true` | 400 prompt, 241 completion, 641 total tokens |
| Read with AI, `demo-assessment-ZF-2025-0031.txt` (`ai_derivative: synthetic_safe`) | 200 | `source: ai`, model `standard`, `validated: true`, 323 characters | 160 prompt, 77 completion, 237 total tokens |
| Briefing (GET `/api/briefing`) | 200 | `source: template`, `model output withheld by role visibility check; use the manual route` | none shown |
| Suggest my top 5 (POST `/api/ai/priority`, n=5, 5, 3) | 200 | `source: template`, `release_denied: false`, `model output failed validation`, `origin: decision_rule`; 3 of 3 calls, plus 1 earlier call | model reached (latency about 2.2 s) |

The funding draft and document reads now publish model text, which the earlier note could only show as quarantined. The fallback for briefing and priority is the intended safe route, not a release denial.

Priority validation: one candidate case has an open safety issue, `critical_misses` requires the model's top n to cover it, and every returned item needs a citation that resolves to a source label. The raw model output is not retained, so which rule failed is not observable. I did not weaken the check; the cause is unproven.

## Spans (log-cutover-test, 30 minutes to 01:34 UTC)

* `AppRequests`: 937, newest 01:33:39Z, role `zava-forward-api`.
* `AppDependencies` names: `publish agent-tasks` 814, `db.transaction` 509, `chat` 14, `invoke_agent briefing` 5, `invoke_agent priority` 4, `invoke_agent funding-draft` 2, `invoke_agent read-document` 2, `invoke_agent quality-evidence` 2. Names carry no content.
* 24 hours: `AppRequests` 19,692 and `AppDependencies` 37,990, newest within one minute of the query.

## Role decision

Unchanged and recorded: the Programme Manager is not added to `briefing` or `read_document` (registry scope, `permission_version` digest would revoke released records). The only working staff sign-in is the Programme Manager; the second credential file is rejected by the app (HTTP 401), so no Coordinator, Grants or Quality Inspector session exists. The Programme Manager session still reached `read_document`: a code search shows the legacy registry `roles` list feeds `permission_version` (release binding) but `Store.read_document` and `run_document` gate only on the staff-role set (`_doc_role`), so the list is not enforced at dispatch. That gap between the registry statement and enforcement is recorded as a follow-up for the owner; tightening it would stop the demo's only account from reading documents, so no code was changed.

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Proven for dispatch; model text shown for two | funding_draft and read_document show model text; priority and briefing dispatch (prior note: 6,168 and about 1,400 tokens; `invoke_agent priority` and `briefing` spans today) but their output is withheld or fails validation. Briefing as a Coordinator is untested |
| Role decision recorded | Proven | This note, the 2026-11-30 and 2026-12-01 notes and the runbook row |
| Read with AI reaches the model | Proven | 237 tokens, `source: ai`, `validated: true` on the `synthetic_safe` fixture; run as Programme Manager, not a registry-listed role (see Role decision) |
| Spans visible in appi-cutover-test | Proven | Counts and span names above |

Unproven, with reason: a Coordinator-role briefing and Read with AI (no such session exists for the demo); the cause of priority validation failure (raw output not retained); the original Allow AI suggestions template fallback text on the work screens (not re-shot).
