# Issue 2599 r6 details

1. Test in `src/api/tests/test_quality_sensors.py` `ListingReadCount`: seed 5 sensor homes, clone cases to 46 distinct cases, one task per case, count `set_trace_callback` statements; assert case-row reads <= 2, `now` reads <= constant, total statements below a constant independent of cases.
2. `Assistants._prefetch_cases(db, ids)` in `assistants.py`: chunks of 500, writes `memo[("case-row", id)] = body or None`.
3. `snapshot(db, cap, c, now=None, reads=None)`; `_view` passes `once(("now",))` and `memo.get("sensor_reads")`; procurement via `once`.
4. `sensor_view.SensorReads`: bulk `ROW_NUMBER` selects and a shared control cache used by `_controls`; `capture_source(..., reads=None)` and `consent(..., reads=None)`.
5. `telemetry.stage("listing.prefetch")` around the prefetch inside the views stage.
