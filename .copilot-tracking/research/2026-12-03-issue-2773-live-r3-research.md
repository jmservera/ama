---
title: Issue 2773 r3 research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

* The issue has no tickable list; criteria are those of the r2 table. Open at r2: live 8-character `gap.source` withhold (fixed locally, not deployed), 8-character contacts purpose and 10-character invoice status withholds (values unidentified), 21/30 score.
* Revision timeline (az, `revisions.txt`): `0000329` was created 2026-12-03T13:17:49Z from image `1bd16e328`, the commit that contains the r2 `_is_provenance_label` fix; `0000330` (image `32d9eca3e`) is live.
* Log Analytics (`other-case-withheld-by-revision.tsv`): 8-character `gap.source` withholds occur on 0000325, 0327, 0328 (last 13:13:06Z) and none on 0000329 (26 minutes of traffic, 175 chat or guard lines) or 0000330 (16 minutes, 127 lines), while other-case 10-character and 9-character withholds still appear on 0329, so the screen is active.
* Remaining other-case withholds: 10-character `finance.invoices.n.status` (the seeded statuses are not documented in code; values need other cases' stored data) and 9-character `service_requests.n.route` (new in this pass). Not identified; not reading other cases' data.
* No src change is justified without knowing the values: a blanket exemption of invoice status would weaken a security control.
