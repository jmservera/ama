# Issue 2599 r6 plan

* [ ] 1. Statement-count regression test at 46 cases (fails before the change).
* [ ] 2. `_listing` prefetches case rows in one chunked query into the memo.
* [ ] 3. One `now()` and one procurement read per listing.
* [ ] 4. `sensor_view` set-based reads and shared control cache; `snapshot` and `_sensors_granted` use them via the listing memo.
* [ ] 5. Span-only `telemetry.stage` under views for prefetch.
* [ ] 6. Tests, ruff, mypy, research note, README index, log; changes record with per-criterion table; review; commit.

Details: `.copilot-tracking/details/2026-12-01/issue-2599-live-r6-details.md`. Critique: `.copilot-tracking/critique/2026-12-01/issue-2599-live-r6-critique.md`.
