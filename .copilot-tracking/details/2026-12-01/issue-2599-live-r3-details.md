---
title: Issue 2599 r3 details
ms.date: 2026-12-01
---

* Phase 1: `_controls` collects `wanted` (indexed plus named sensor ids, sorted), fetches `sensor_id,body` in chunks of `CONTROL_BATCH` = 500, then runs the unchanged per-sensor consent and completeness checks over the map.
* Phase 2: `_view` passes its `once` helper to `_withhold_sensors` and `_sensors_granted`, keyed `("consent", case_id, frozenset(ids))`. Other callers keep the unmemoised path.
* Phase 3: tests seed 5 homes x 30 controls; assert at most 2 per home control-body statements and consent calls in one listing (was 300), and that a declined control withholds only that home. Commands: `python3 -m unittest tests.test_quality_sensors tests.test_assistants` from `src/api` with the documented `PYTHONPATH`; `python3 -m mypy` in `src/core` and `src/api`; ruff check and format check on changed files.
* Phase 4: note `docs/reference/research/issue-2599-proposals-listing-consent-reads-2026-12-01.md`; index in `docs/reference/README.md`; append `docs/reference/log.md`.
