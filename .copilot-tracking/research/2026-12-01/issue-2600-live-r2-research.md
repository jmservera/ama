---
title: Issue 2600 round 2 research (2026-12-01)
ms.date: 2026-12-01
---

Disposition: executed (targeted); the earlier round's notes are reused for dispatch, role decision and Read with AI. Planning Readiness: Ready.

## Live state (15:38 to 15:41 UTC)

* `ca-cutover-test-demo-api` latest and latest ready revision both `0000284`, image `bf9d28f07` (an ancestor of this branch base), Healthy.
* Spans in `log-cutover-test`, last 30 minutes: `AppDependencies` 1601, `AppRequests` 552, role `zava-forward-api`, `invoke_agent priority` present.
* Priority probe as the Programme Manager (`.copilot-tracking/evidence/2026-12-01/issue-2600-live-r2/diag_priority*.py`): HTTP 200, `source: template`, `validated: false`, `fallback_reason: model output failed validation`, `release_denied: false`, usage 5806 prompt and 364 completion tokens (the model produced text), `ai_output: null`, one hazard case `ZF-2025-0331` (deterministic rank 5).

## Finding

`Store.ai_priority` stores `ai_output=None` when the raw text matches `FORBIDDEN` or a withheld value (a privacy control). With 364 completion tokens the text was not empty, so the null output means a forbidden or withheld-value match, but the record carries no content-free class of the rejection, so that cause cannot be told apart from a shape, citation or critical-miss failure. That is an observability gap, not a bypassable control.

## Options

1. Add a content-free `validation_failure` code to the priority record (fixed vocabulary, no model text). Chosen: small, no control weakened, testable.
2. Retain the raw text: rejected (weakens the withheld-value control).
3. Change prompt or validator: rejected (cause unknown; would guess).

## Unchanged

Role decision (Programme Manager not added to `briefing` or `read_document`) stands. No Coordinator, Grants or Quality session exists (second credential file returned HTTP 401 in the earlier round).
