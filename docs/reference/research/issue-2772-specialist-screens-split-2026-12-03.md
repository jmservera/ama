---
title: Issue 2772 specialist screens split, evidence note
description: Home selection screen and single-home specialist view, with go-to-specialist-view links; per-criterion proof for the synthetic demo
ms.date: 2026-12-03
---

## Scope and boundary

Owner demo feedback 2026-12-03: the specialist screens showed a long "Choose a home" side panel beside every case. The issue lists no acceptance criteria, so seven are derived from its title and body. This is the synthetic desktop demo. The proof below ran against a locally served synthetic API (loopback, Chromium via Playwright, synthetic sign-in). A later live run (section Live proof, below) repeated the checks on the deployed demo revision.

## What changed

* `role-screens.js` `roleScreensView` now has two states of `#/screens?screen=ID`. Without `case` it shows the home selection screen: a grid of native-link cards (`.screen-home-grid`), pagination and the overview. With `case=ID` it shows the single-home case view with a "Choose another home" link and no side panel.
* `specialistViewHref` picks the role's own screen (else the first installed screen) and returns nothing when none is installed, so no broken link is shown.
* `app.js` adds "Go to specialist view" to the case page links, under "Open home" in the overview map card, in the map text list and under each case row in the list view.
* `style.css` adds the grid and spacing classes; `design-system.md` documents them.

## Per-criterion evidence

| Criterion | Status | Evidence |
| --- | --- | --- |
| AC1 Home selection is its own screen (grid) | Proven locally | Playwright: 0 `aside.side`, 20 grid cards on selection; [02-home-selection-grid.png](./screenshots/issue-2772/02-home-selection-grid.png) |
| AC2 Case view is a structured single-home view | Proven locally | 0 queue sections on the case view, "Choose another home" present; [03-specialist-case-view.png](./screenshots/issue-2772/03-specialist-case-view.png) |
| AC3 Every case has a go-to-specialist-view link | Proven locally | Case page `ul.case-links` link resolves to `#/screens?screen=resident-choice&case=ZF-1` and lands on the case view; [04](./screenshots/issue-2772/04-case-go-to-specialist-view.png) |
| AC4 Button under open case in map and list | Proven locally | 50 of 50 list rows have the button; map card shows it under "Open home"; [01](./screenshots/issue-2772/01-list-specialist-button.png), [05](./screenshots/issue-2772/05-map-card-specialist-button.png) |
| AC5 Accessibility and content-standard tests | Proven locally | `test_accessibility_baseline` 19 OK, `test_content_standard` 31 OK, role-screen, WCAG and procurement/contractor tests OK; mypy clean |
| AC6 Screenshots | Proven locally and live | Five local and five live desktop screenshots; live set in `screenshots/issue-2772/live/` |
| AC7 No regression of chat, telemetry, isolation | Partly proven | `role_screens_browser_check` 47 PASS, 0 FAIL (no writes, no JS errors, role isolation checks); `test_app_wide_ux`, `test_list_export_inventory`, `test_connected_home_check` OK. Chat and telemetry code untouched; no live telemetry probe run |

## Not proven

* Live chat, telemetry and isolation (AC7): not re-probed live. An App Insights query against `appi-cutover-test` returned `BadArgumentError` and an empty result, so no live span evidence was recorded.
* Person-run assistive-technology testing and the map list screen-reader check are not needed for the demo (owner decision 2026-11-18).
* A true map variant of the selection screen was not built: the grid is the selection screen and the existing overview map already selects a home and now links to the specialist view.

## Live proof (2026-12-03)

Target: `ca-cutover-test-demo-api`, revision `--0000327`, image `zava-forward-api:b7403a68d`, which is `main` after the split (`3be846a2e0`). Chromium via Playwright at 1440 x 900, signed in as the synthetic test user (role Retrofit Programme Manager, screen `asset-board`); credentials were read at runtime and never printed. No data was written.

| Criterion | Live result | Evidence |
| --- | --- | --- |
| AC1 Selection screen | Proven live | `#/screens?screen=asset-board` shows 20 grid cards, 0 `aside.side`, "443 permitted cases"; [02](./screenshots/issue-2772/live/02-home-selection-grid.png) |
| AC2 Single-home case view | Proven live | `&case=ZF-2025-0122` shows "Choose another home" and "Selected home", 0 `aside.side`, loaded in 7.3 s; [03](./screenshots/issue-2772/live/03-specialist-case-view.png) |
| AC3 Link in every case | Proven live | Case page link `Go to specialist view` to `#/screens?screen=asset-board&case=ZF-2025-0122`; click lands there; [04](./screenshots/issue-2772/live/04-case-go-to-specialist-view.png). Sampled one case only |
| AC4 Button in list and map | Proven live | All 50 rows on All cases have the button (50 of 50); selecting a map marker shows `Open home` then `Go to specialist view` in the card; [01](./screenshots/issue-2772/live/01-list-specialist-button.png), [05](./screenshots/issue-2772/live/05-map-card-specialist-button.png) |
| AC7 No regression | Partly proven live | 0 page JavaScript errors across the run; sign-in, list, map and case loads all returned 200. Chat, telemetry and cross-role isolation not exercised live |

Observation: the first live load of a case view can take tens of seconds (an early run saw the evidence still loading after 2 minutes; a later direct load took 7.3 s). The cause was not isolated and the issue does not specify a latency criterion; it is recorded, not fixed.

## Method

Design followed the ux-ui-designer job framing (pick a home, then work its evidence), the design-taste-frontend restraint rules (no motion, no framework swap, Fluent 2 tokens) and the web-design-guidelines source fetched 2026-12-03 (native links, visible focus reuse, no `transition: all`, status in words). The project content standard keeps sentence case over the guideline's Title Case.
