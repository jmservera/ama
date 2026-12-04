---
title: Changes for issue 2831
date: 2026-12-04
---

Status: implemented 2026-12-04. Tier: FULL applies (src changed); the coordinator runs the gate. No `rpi-checks.py --all` here.

## Files

* `src/core/src/zava_forward/core/insights.py`: `map_view` adds `selected`.
* `src/api/src/zava_forward/api/web/app.js`, `style.css`: viewport count label; numbered shared-position marker with a picker.
* `src/api/src/zava_forward/api/web/grounding-reader.js`: closes the dialog on `hashchange`.
* `scripts/demo/check_demo_baseline.py` and its tests: new `map` area (count, flagship position, dialog source, 5-click browser route).
* Tests: `test_ui_support.py` (selected count, needles); `test_map_lazy_sensors.py` fixture now uses distinct coordinates; `test_map_home_card_narrow_layout.py` expects the picker in the stage.
* Docs: runbook, demo-baseline, research note `docs/reference/research/2026-12-04-issue-2831-demo-map-live.md`, KB index and log.

## Validation run

* Baseline check unit tests 17 pass; ruff clean. Fail-before shown: dialog check fails without the listener; live check FAILs on the deployed image (map in view 5 vs list 46, no grouped marker).
* api tests (ui_support, map_*, grounding_reader, app_js_notices, accessibility_baseline, content_standard, wcag baselines, coordinator, employee acceptance): pass after the fixture fixes. Core mypy: 3 pre-existing missing-stub errors, none in changed files. `test_sql_reads_at_60000` failed once under load 13 and passed alone.
* Local Playwright route: 5 clicks to `#/case/ZF-2025-0031`; dialog closes on navigation.
* Not run: full gate, hosted CI, live after-deployment checks.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Reach ZF-2025-0031 from the map, Waiting 60+ days on, in 5 clicks or fewer | Proven locally, unproven live | Local run 5 clicks; live image has no picker until deployed |
| Map count equals list count or is labelled | Proven locally, unproven live | Live 46 = 46 selection; new label and `selected` tested; live viewport counts differ until deployed |
| Dialog closes on navigation | Proven locally, unproven live | Local run; unit and source check |
| Limit raises or role assignments | Not applied | None needed for these sections |
