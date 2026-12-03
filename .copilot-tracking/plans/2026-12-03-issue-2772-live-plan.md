---
title: Issue 2772 plan
date: 2026-12-03
task: issue-2772-live
---

## Phases

* [ ] P1 role-screens.js: add `specialistViewHref(caseId)`; split `roleScreensView` into selection grid and case view.
* [ ] P2 app.js: specialist link in `caseView` case-links, button under "Open home" in map card and map text list, and under each case in the list view.
* [ ] P3 style.css: `.screen-home-grid` cards, `.screen-actions`.
* [ ] P4 Update pinned tests; add focused tests for both states and links.
* [ ] P5 Run affected tests, mypy, accessibility and content tests; Playwright screenshots; research note with per-criterion table.

Tier: FULL (src change); the coordinator runs the gate, no rpi-checks --all here.
Details: `.copilot-tracking/details/2026-12-03-issue-2772-live-details.md`
Critique: `.copilot-tracking/plans/2026-12-03-issue-2772-live-critique.md`
