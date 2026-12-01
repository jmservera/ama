# Changes r6

Tier: FULL (src change); the coordinator runs the gate; `rpi-checks.py --all` not run here.

* src/core/src/zava_forward/core/assistants.py: `_prefetch_views` (case rows in chunked `IN` reads, one clock read, sensor reads for all quality homes) under a `listing.prefetch` stage; `snapshot` takes the listing memo (clock, procurement, sensor reads); `_sensors_granted` shares the reads.
* src/core/src/zava_forward/core/sensor_view.py: `SensorReads`, `_select_many` (ROW_NUMBER per home), shared control cache in `_controls`, optional `reads` on `capture_source` and `consent`.
* src/core/src/zava_forward/core/telemetry.py: span-only stage name `listing.prefetch`; no meter or event field.
* src/api/tests/test_quality_sensors.py: 46-case statement-count test (failed before the change) and a listing-versus-detail equality test across consent states.
* docs/reference/research/issue-2599-views-stage-sql-roundtrips-2026-12-01.md, README index, log; one dead relative link in the r5 profile note made plain text (it failed `test_live_doc_links`).

Result: 753 to 27 statements for 46 cases locally; `sensor_consumer.py` untouched.

Validation: api `test_quality_sensors` and `test_assistants` 387 OK (168 skipped); ruff clean; api mypy clean; core mypy 3 errors identical to baseline. Full core discover: 4515 tests, 36 failures and 22 errors, all in `test_device_registry_azure` (Azure SDK missing), `test_telemetry` (OTLP exporter, 2, identical at baseline), `test_discovery_assistant_demo` (package not installed) and, before the link fix, `test_live_doc_links` (now OK). SQLite only; Azure SQL not exercised.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven earlier | Notes for #2650 and #2656 |
| rai-metrics returns clean 24 h metrics | Unproven | Live blocked on persisted events over 10,000; no deploy or live read here |
| Proposals under 10 s live | Unproven | 753 to 27 local statements; no gated deploy or live re-measure |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset |
