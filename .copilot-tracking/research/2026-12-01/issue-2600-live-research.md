---
title: Issue 2600 live research (2026-12-01)
ms.date: 2026-12-01
---

Disposition: executing. Planning Readiness: pending. Starting point: the 2026-11-30 note
docs/reference/research/issue-2600-release-records-live-2026-11-30.md (criteria 2 and 4 proven; 1 and 3 unproven).
Question: has anything changed that lets criteria 1 and 3 be proven without weakening admission?

## Findings (read-only, 2026-12-01 01:2x UTC)

* Live `ca-cutover-test-demo-api` latest = latest ready = `--0000270`, image tag `ad52420e8`, equal to the worktree `src/` build (HEAD 0d7e15af19 only adds rubric commits), so locally computed bindings match.
* Env on the app: `ZF_ASSIST_RELEASE_APPROVERS` already appoints the Programme Manager persona (owner-set); `AI_*` versions `gpt-4.1-nano-2025-04-14`, deployment `standard`; `ZF_OTEL_EXPORTER=otlp` with `otel-collector` sidecar.
* `assistant_release.record` + `POST /api/assistants/releases` is the legitimate route: Programme Manager in the approver list, live intent needs `approved_by` and `named_approval_id`. `demo_release._body` builds bodies; a local in-memory dry run passes live admission for all four tasks.
* Spans: `AppRequests` 19,692 and `AppDependencies` 37,990 for `zava-forward-api` in 24 h, newest within a minute (criterion 4 re-proven).
* Only one working staff account (Programme Manager). A second credential file returns 401 at the app. No Coordinator, Grants or Quality account exists, so `briefing` and `read_document` cannot be exercised by a permitted role.
* Role decision unchanged: PM not added to `briefing` or `read_document` (registry; widening changes `permission_version`).

Disposition: executed. Planning Readiness: Ready. Approval basis for `named_approval_id`: the owner's 2026-11-30 request in issue 2600 and the 2026-11-18 decisions, referenced as `owner-demo-2600-2026-11-30`; it is not DPO, Legal or a real resident-facing authorisation.
