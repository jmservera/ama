---
title: Issue 2599 r4 changes
ms.date: 2026-12-01
---

Refs #2599. Tier FULL (source changed); the coordinator owns the gate. `rpi-checks.py --all` was not run.

## Files

* `src/core/src/zava_forward/core/telemetry.py`: `stage` span-only context manager, closed `StageName`.
* `src/core/src/zava_forward/core/assistants.py`: `authorize(..., once)`, `_body`, `_events_page`, `_view(preloaded)`, listing batching and stage spans.
* `src/api/tests/test_quality_sensors.py`: statement-count and parity tests in `ListingReadCount`.
* `src/core/tests/test_telemetry.py`: stage test.
* `docs/reference/research/issue-2599-proposals-listing-stage-timing-batched-reads-2026-12-01.md`, index and log.

## Validation

* `tests.test_quality_sensors`, `test_assistants`, `test_sensor_trend_summary`, `test_iot_seed_to_quality_ui_bridge`, `test_assistant_release`, `test_assistants_dispatch` in `src/api`: 495 tests OK (184 skipped, SQL-only).
* `src/core` `tests.test_telemetry`: new test passes; 2 errors (missing OTLP exporter package) are identical without the change.
* ruff check and format clean on changed files; `mypy` in `src/api` clean; `src/core` reports the same 3 pre-existing errors.
* Local statements for the 20-task seed: 225 to 123. SQL Server was not exercised.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm fixed in code | Proven earlier (#2650, #2656) | Earlier rounds; unchanged here |
| rai-metrics clean 24 h metrics | Unproven | Waits for the over-limit rows to age out of the 24 h window; no code change |
| Proposals under 10 s live | Unproven | Local statement counts only; needs deploy and re-measure; no deploy in this task |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset; owner decision |
