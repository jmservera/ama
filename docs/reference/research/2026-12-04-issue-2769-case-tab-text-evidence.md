---
title: Issue 2769 case tab text evidence
description: Live demo word counts per case tab before and after folding record details, with per-criterion status
ms.date: 2026-12-04
---

Evidence for issue #2769 (synthetic demo, desktop). Method, outputs and screenshots are in `2026-12-04-issue-2769-live/` (`live_tabs.py`, `before-tabs.json`, `after-tabs.json`, PNG per tab). Sign-in used the demo test user read at runtime; no credential is stored.

| Tab (case ZF-2025-0031) | Before | After |
| --- | --- | --- |
| Overview | 140 | 117 |
| Blockers and safety | 919 | 679 |
| History | 260 | 237 |
| Resident | 907 | 907 |
| Quality and handover | 615 | 615 |
| AI assistance | 682 | 682 |

The after run used the live API data with the locally changed `app.js` swapped in, because the change is a local commit and not deployed. The per-criterion proven and unproven table, validation list and reasons are in `reports/2026-12-04/issue-2769-live-r2/rpi/issue-2769-live-changes.md`. Open: Resident, Quality and AI tabs are not reduced; person-run assistive-technology testing is excluded for the demo.
