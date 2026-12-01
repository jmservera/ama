---
title: Issue 2599 r3 plan, batch consent reads in the proposals listing
ms.date: 2026-12-01
---

Tier: FULL (src code changes); the coordinator runs gates, `rpi-checks.py --all` is not run here.

* [ ] Phase 1: batch the per-sensor control-body reads in `sensor_view._controls`
* [ ] Phase 2: read consent once per home per listing through the `_view` memo
* [ ] Phase 3: add `ListingReadCount` tests in `src/api/tests/test_quality_sensors.py` (statement count; decline still withholds), run the sensor, assistants and listing suites, mypy and ruff
* [ ] Phase 4: research note with per-criterion table under `docs/reference/research/`, index and log entries

Details: [details](../../details/2026-12-01/issue-2599-live-r3-details.md). Critique: [critique](../../critique/2026-12-01/issue-2599-live-r3-critique.md).
