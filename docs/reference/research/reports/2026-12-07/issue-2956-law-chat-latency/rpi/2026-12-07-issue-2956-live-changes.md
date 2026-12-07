# Changes: issue 2956

Status: implemented. Synthetic demo data only. Issue 2956 does not exist on GitHub, so criteria are derived from the task goal.

## Files

* `src/core/src/zava_forward/core/ai_consumption.py`: `dispatch_check` decides on a lock-free `port.reading()` connection with an uncached `_fetch` (no `_cache_lock`); with no hold it returns without taking the exclusive write lock. Any hold repeats the unchanged locked check, which writes the alert and raises `DispatchHeld`. Hold logic moved to `_dispatch_hold`, shared by both paths. Ports without `reading` use the old path.
* `src/core/src/zava_forward/core/assistants.py`: `transaction` annotates the span with the write-lock wait.
* `src/core/src/zava_forward/core/telemetry.py`: `lock_wait_ms` annotation maps to `zf.db.lock_wait_ms` (count).
* Tests: `test_ai_consumption.py` (two dispatch_check tests), `test_assistants_get_no_write_lock.py` (lock-wait span attribute).

Metering semantics unchanged: reserve, complete, alert events and hold reasons are the same; no new event kinds.

## Validation (tier FULL, source change; coordinator runs the gate, `rpi-checks.py --all` not run)

* Core suite: 4694 tests; the 57 failures/errors are `test_device_registry_azure` (54), `test_discovery_assistant_demo` (1) and `test_telemetry` (2, missing `opentelemetry.exporter`). The first two modules fail identically with changes stashed (55 of 57); the two telemetry errors reproduce on baseline.
* `test_ai_call_site_inventory`, `test_quality_sensors_e2`, `test_quality_sensors_c7` (api) and `test_chat_model` (agents): pass.
* mypy in `src/core`: 3 errors, identical on baseline (missing exporter stubs, unused ignore). ruff check on changed files: pass.

## Criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Lock-wait instrumentation in `assistants.transaction` | Proven by test | `test_transaction_span_records_the_write_lock_wait` |
| C2 Evaluate `dispatch_check` on a read connection | Proven (design and tests) | Research and critique notes; cached read rejected (cache-lock inversion), uncached read with locked fallback adopted; two tests |
| C3 Smallest tested change cutting the pre-model wait, metering unchanged | Proven locally for SQLite | `test_dispatch_check_without_a_hold_never_takes_the_write_lock`, `..._with_a_hold_repeats_under_the_lock_and_alerts`; MSSQL blocking behaviour not exercisable locally |
| C4 Law chat under 10 s live | Unproven | Needs a deploy of this change to `ca-cutover-test-demo-api`; the brief authorises no production change, so no live rerun was made |
| C5 Local commit, not pushed | Proven | Commit recorded below |
