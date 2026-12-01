---
title: Issue 2600 live changes (2026-12-01)
ms.date: 2026-12-01
---

Tier: focused (documentation, evidence and a capstone hash sync; no src change). Basis: no permission, deployment, security control or gate change. Hosted CI for the exact head is not observed (local commit only).

## Divergence from the plan

Between research and implementation a concurrent rollout moved the app from `0000270` to `0000271` (image `19914ab7b`, the quarantine fix) and main already held four releases in force. The planned release POSTs were therefore not run (a second set would only supersede them); the branch was fast-forwarded to `19914ab7b` before editing. No Azure mutation was made.

## Changes

* New note [issue-2600-live-postdeploy-2026-12-01.md](../../../docs/reference/research/issue-2600-live-postdeploy-2026-12-01.md); index and log entries.
* Runbook row updated with the post-deploy result; the speaker-script copy of the row and `validation.json` `runbook_sha256` synced by hand to the new hash (`Invoke-Capstone.ps1 -Action Verify` needs a built pptx in the output directory and could not run without one); `tools.test_capstone_pitch_docs` 19 tests OK.
* Evidence scripts under `.copilot-tracking/evidence/2026-12-01/issue-2600-live/` (credentials read at runtime, only labels and counts printed).
* Local dry run: `demo_release.provision` with the deployed binding passed live admission for all four tasks (in-memory SQLite, placeholder approver).

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Proven for dispatch; text shown for 2 of 4 | funding_draft 641 tokens and read_document 237 tokens publish model text; priority fails output validation (4 of 4), briefing is withheld for the Programme Manager session; spans `invoke_agent priority/briefing` present. Coordinator-role briefing unproven (no such session) |
| Role decision recorded | Proven | Note, runbook row. Follow-up: registry `roles` for legacy tasks is not enforced at dispatch |
| Read with AI reaches the model | Proven | 237 tokens, `source: ai`, validated, `synthetic_safe` fixture; run as Programme Manager |
| Spans visible in appi-cutover-test | Proven | 937 requests in 30 minutes, 19,692 and 37,990 in 24 hours, content-free names |

Unproven: Coordinator, Grants or Quality session behaviour; priority validation failure cause (raw output not retained); hosted CI.
