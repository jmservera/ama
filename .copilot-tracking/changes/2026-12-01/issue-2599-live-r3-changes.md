---
title: Issue 2599 r3 changes record
ms.date: 2026-12-01
---

Status: implemented. Tier FULL (source changed; coordinator owns the gate, `rpi-checks.py --all` not run). Plan: [plan](../../plans/2026-12-01/issue-2599-live-r3-plan.md). One divergence: source edits were first made before the plan was recorded, then reverted and reapplied after the `implement-start` witness.

## Files

| File | Change |
| --- | --- |
| `src/core/src/zava_forward/core/sensor_view.py` | `_controls` reads control bodies in keyed `IN` chunks (`CONTROL_BATCH` 500) instead of one statement per sensor |
| `src/core/src/zava_forward/core/assistants.py` | `_view` passes its memo to `_withhold_sensors` and `_sensors_granted`; consent read once per home and sensor set per listing |
| `src/api/tests/test_quality_sensors.py` | New `ListingReadCount` (statement count, declined control still withholds); existing keyed-read assertion accepts the `IN` form |
| `src/core/tests/test_challenge_no_retaliation_220.py` | Stub for `_sensors_granted` accepts the new optional argument |
| `docs/reference/research/issue-2599-proposals-listing-consent-reads-2026-12-01.md`, `docs/reference/README.md`, `docs/reference/log.md` | Evidence note, index, log |

## Validation

* `src/api`: `tests.test_quality_sensors` 195 OK (94 skipped, MSSQL); `test_assistants`, `test_sensor_trend_summary`, `test_iot_seed_to_quality_ui_bridge`, `test_assistant_release` OK in the 489-test run apart from the one assertion fixed afterwards.
* `src/core`: sensor and challenge tests OK after the stub fix.
* `ruff check` and `ruff format --check` clean on changed files; `mypy` clean in `src/api`; `src/core` shows 3 pre-existing errors identical without the change.
* New test fails without the fix (300 control reads against a limit of 10).

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven (lock holder, storm); event-kind breakdown unproven | #2650, #2656; 0000272 live note; SQL firewall blocks the breakdown |
| rai-metrics clean 24 h metrics without weakening reconciliation | Unproven | Live `blocked`, 16307 over 10,000; no change here; clears by window expiry (about 2026-12-02 01:30 UTC, arithmetic only) |
| Proposals endpoint under 10 s live | Unproven | Local statement count 615 to 225 and control reads 300 to 10 or fewer; live seconds need a deploy, not done here |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset on revision 0000012 |

Evidence note: `docs/reference/research/issue-2599-proposals-listing-consent-reads-2026-12-01.md`.
