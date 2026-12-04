---
title: Issue 2600 live critique (2026-12-01)
ms.date: 2026-12-01
---

Executed once on the final candidate plan. Verdict: Approve with conditions.

* Risk: an approval id that suggests real DPO/Legal sign-off. Disposition: applied; the id references only the owner's demo request and the record text says constructed synthetic demo, bounded 7 days, 200 calls.
* Risk: `evidence_class: actual` on a constructed demo. Disposition: required by live admission (`missing_binding`); the issue asks not to bypass the check, so the record stays honest in its note and evidence list.
* Risk: claiming four tasks when only PM can sign in. Disposition: applied; priority and funding_draft are exercised live, briefing and read_document are proven only to be admitted (release exists, admission passes), not dispatched. Table says so.
* Risk: concurrent deploy. Disposition: check revisions and activity log immediately before the write.
* Risk: leftover state. Disposition: releases expire in 7 days and can be revoked; a failed probe leaves none; no throwaway Azure resource is created.
* Conflicts with confirmed decisions: none.
