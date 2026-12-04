---
title: Phase details for issue 2831
date: 2026-12-04
---

## Phase 1
Files: `src/core/src/zava_forward/core/insights.py` (`map_view` adds `selected`), `src/api/src/zava_forward/api/web/app.js` (`renderView` info text). Test in `src/api/tests` or core tests.

## Phase 2
`app.js`: group `items` by `lat,lon`; groups of one keep the current marker; larger groups use a `map-marker map-group` marker with a count; click/keyboard opens `picker` list inside the sidebar. CSS in the web stylesheet.

## Phase 3
`grounding-reader.js`: `root.addEventListener("hashchange", ...)` closing an open dialog.

## Phase 4
`check_demo_baseline.py`: `check_map_count(map, cases_total)` pure function; `check_shared_markers(items)` pure; `check_map_route` browser step run in `main` via Playwright with `--with-browser-map`; static source check of grounding-reader. Unit tests in `test_check_demo_baseline.py`.

## Phase 5
Docs as in plan.
