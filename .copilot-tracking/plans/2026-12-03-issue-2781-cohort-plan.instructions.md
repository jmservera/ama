---
applyTo: '.copilot-tracking/changes/2026-12-03/issue-2781-cohort-changes.md'
---
# Plan: issue 2781 live cohort

Tier: FULL classification (src change), no `rpi-checks.py --all`; targeted tests, mypy and ruff run.

* [x] Phase 1: live apply of 0355 granted plus 760-day window via `merge-apply` (done in research window; evidence in changes).
* [ ] Phase 2: `sensor_map.summary` reports consent-withheld for a declined home without readings; add a test in `src/api/tests/test_map_sensors.py`.
* [ ] Phase 3: `check_demo_baseline.GRANTED_STATES` includes offline and future-dated; extend `scripts/demo/test_check_demo_baseline.py`.
* [ ] Phase 4: re-run the live check, record per-criterion table.
