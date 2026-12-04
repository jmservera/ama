---
title: Issue 1288 live r17 plan
ms.date: 2026-11-29
---

Tier: FULL if `src` changes (it will); no `rpi-checks.py --all` here, the coordinator runs gates.

* [ ] Phase 1: Live walkthrough bounded by a fresh finite allowance: observe proactive dispatch, model call, flag; Playwright UI proof. Details: [details](../../details/2026-11-29/issue-1288-live-r17-details.md).
* [ ] Phase 2: Add `_output_violation` naming the withholding rule, `role_withheld_reason` on proposal views, unit test.
* [ ] Phase 3: Revert live variables, write the evidence note and the per-criterion table, review, commit.
