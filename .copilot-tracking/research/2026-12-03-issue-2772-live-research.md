---
title: Issue 2772 research - split Specialist screens
date: 2026-12-03
task: issue-2772-live
---

## Scope

Issue #2772 (owner demo feedback 2026-12-03) has no ticked or listed acceptance criteria. Derived criteria from the title and body:

* AC1 Home selection is its own screen (grid), not a long "Choose a home" side panel.
* AC2 The specialist case view is a structured single-home view without the queue panel.
* AC3 Every case has a "go to specialist view" link.
* AC4 The overview map and list have a button under "Open home" / the case entry.
* AC5 Accessibility and content-standard tests pass.
* AC6 Screenshots (live, Playwright) show both screens.
* AC7 No regression of chat relaxations, telemetry or isolation.

## Evidence found

* `src/api/src/zava_forward/api/web/role-screens.js` `roleScreensView` renders `<div class="layout"><aside class="side">queue</aside><div class="main">overview + selected</div></div>`; the queue is the "Choose a home" panel (20 rows per page) and is shown beside every selected case.
* Case page links list: `app.js` `caseView` (`ul.case-links`, around line 1326) has Back to the list, Versioned home case, Building link; no specialist link.
* Overview map: `app.js` `mapPanel` has `navigate = a.btn "Open home"` in `homeCard`; the list view is `listView` (`a.item` per case) and the map text list (`renderList`).
* Role to screen mapping already exists (`ROLE_HASH_SCREENS`, `roleScreens` registry filtered by `me.user.role`).
* Tests that pin the structure: `test_role_screens*.py`, `test_*_screen_wcag*.py`, `test_accessibility_baseline.py`, `test_content_standard.py`, `test_workspace_scripts.py`.

## Design (ux-ui-designer approach, design-taste-frontend, web-design-guidelines)

* Job: "I pick the home I am working on, then work its evidence without scrolling past 20 other homes."
* Two states of the same route `#/screens?screen=ID`: no `case` gives the selection screen (card grid, pagination, overview); `case=ID` gives the case view with one "Choose another home" link back.
* Desktop only demo. Fluent 2 tokens and existing classes reused; no framework swap. Status stays in words; cards are native links; no motion added.
* Map variant: the existing overview map already selects a home; its card gains the specialist button, so map-driven selection needs no second map.

## Planning readiness

Ready. Live proof needs sign-in with the test user read at runtime and Playwright against `ca-cutover-test-demo-api`; the live app only shows this change if redeployed, which is outside this task's Azure remit (no production changes). Live criteria will be proven against the locally served app with live-equivalent flow where the deployed revision lacks the change, and the gap recorded.
