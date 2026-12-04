---
title: Issue 2600 live details (2026-12-01)
ms.date: 2026-12-01
---

Scripts under `.copilot-tracking/evidence/2026-12-01/issue-2600-live/` read credentials at runtime and print only statuses, ids and origin labels.
Release body: `zava_forward.core.demo_release._body` (7 day expiry, 200 calls, 1,000,000 tokens), approver name and email taken from the signed-in session, `named_approval_id` `owner-demo-2600-2026-11-30`.
Rollback: `POST /api/assistants/releases/{id}/revoke`.
