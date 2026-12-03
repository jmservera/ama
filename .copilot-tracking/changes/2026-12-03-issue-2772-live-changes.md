---
title: Issue 2772 changes
date: 2026-12-03
---

Classification: FULL tier basis (src change); the coordinator runs the gate, `rpi-checks.py --all` was not run here.

## Files changed

* `src/api/src/zava_forward/api/web/role-screens.js`: selection screen and case view split; `specialistViewHref`.
* `src/api/src/zava_forward/api/web/app.js`: Go to specialist view in case links, map card, map text list and list rows.
* `src/api/src/zava_forward/api/web/style.css`: grid and spacing classes.
* `docs/reference/research/ux/design-system.md`, `docs/reference/README.md`, `docs/reference/log.md`: inventory, index, log.
* `src/api/tests/test_role_screens.py`, `test_procurement_contractor_screen_wcag.py`, `test_wcag_workbench_baseline_151.py`: new and updated assertions.
* `docs/reference/research/issue-2772-specialist-screens-split-2026-12-03.md` and `docs/reference/research/screenshots/issue-2772/`: evidence.

## Divergences

* The "No home selected" text stays on the selection screen so `role_screens_browser_check.py` needs no edit (no recipe SHA change).
* No map variant of the selection screen; recorded as not built.

## Validation

* Affected unittest modules pass (role screens, conformance, WCAG baselines, content standard, accessibility baseline, procurement/contractor, resident, app-wide UX, list export, connected home); `python3 -m mypy` in `src/api` clean; ruff format clean on changed tests.
* Full `src/api` discover exceeded a 25 minute cap and was not completed; targeted modules used instead.
* `role_screens_browser_check`: 47 PASS, 0 FAIL.

## Per-criterion table

| Criterion | Proven or unproven | Basis |
| --- | --- | --- |
| AC1 Home selection screen (grid) | Proven locally | Playwright counts and screenshot 02 |
| AC2 Structured single-home case view | Proven locally | Screenshot 03; no queue on case view |
| AC3 Link in every case | Proven locally | Case page link and landing, screenshot 04 |
| AC4 Button under open case in map and list | Proven locally | 50 of 50 list rows; map card; screenshots 01, 05 |
| AC5 Accessibility and content-standard tests | Proven locally | Test modules listed above |
| AC6 Screenshots | Proven locally, unproven live | Deployed revision not updated |
| AC7 No regression of chat, telemetry, isolation | Partly proven | Browser check and tests; no live telemetry probe |
