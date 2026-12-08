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

## Round 3 (suggestion list folded)

The Resident tab listed one visible summary per suggestion (28 or more on ZF-2025-0031). The suggestion list is now inside one closed details ("Show suggestions on this page"); the status line and Newer/Older buttons stay visible. Live run, same signed-in demo user and data, deployed JS for "before" and local `app.js` plus `panels.js` swapped in for "after" (`2026-12-04-issue-2769-live/r3/`, `live_tabs.py`):

| Tab (ZF-2025-0031) | Before | After |
| --- | --- | --- |
| Overview | 140 | 117 |
| Blockers and safety | 919 | 896 |
| History | 260 | 237 |
| Resident | 907 | 662 |
| Quality and handover | 615 | 615 |

Blockers counts vary by run because live data changes; the AI tab read 113 words in both r3 runs with its count label unavailable, so it is not comparable with the earlier 682. Quality and AI tab reductions remain open. The per-criterion table is in `reports/2026-12-04/issue-2769-live-r3/rpi/issue-2769-live-changes.md`.

## Round 8 (Quality evidence form folded)

Live demo, case ZF-2025-0031, desktop 1440x900. Before is the deployed build; after swaps the local web scripts in with Playwright routing because nothing is deployed. Outputs and screenshots are in `2026-12-05-issue-2769-live-r8/`.

| Tab | Before | After |
| --- | --- | --- |
| Quality and handover | 615 | 462 |
| Blockers and safety | 896 | 896 |
| Resident | 662 | 662 |
| History | 237 | 237 |

The evidence form sits in a closed details that stays open once opened. The case journey browser check passes (91 axe scans, 0 violations). The designer agent review and the per-criterion table are in `reports/2026-12-05/issue-2769-live-r8/rpi/issue-2769-live-changes.md`.

## Round 11 (AI tab and Resident authority folds)

Live demo, case ZF-2025-0031, desktop 1440x900; before is the deployed build, after routes the local web scripts over live data (`2026-12-07-issue-2769-live-r11/`). Resident 662 to 639 words (representative authority rules moved into a closed details); Quality 462, History 237 and Overview 117 are unchanged. Blockers read 782 before and 565 after because live data differs between runs. The AI tab shows "count unavailable" (113 words) because the demo AI backend returned no proposals, so the first-three-cards fold is proven by a unit test only. The per-criterion table is in `reports/2026-12-07/issue-2769-live/rpi/issue-2769-live-changes.md`. Unproven: design-taste skill (public pages only) and assistive-technology testing (excluded for the demo).
