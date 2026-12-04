# Changes: issue 2201 receiver hang, lock and collation

Tier FULL (src change). The worker did not run rpi-checks.py --all; the coordinator owns the gate. Nothing pushed, no PR, no Azure change.

## Files

* src/core/src/zava_forward/core/sensor_consumer.py: explicit COLLATE in the control guard trigger; stale trigger refresh.
* src/api/src/zava_forward/api/iot_stream.py: retry SENSOR_WRITE_LOCK_BUSY in a bounded window; receipt_count.
* src/api/src/zava_forward/api/live_receiver.py: progress heartbeat and hard-deadline watchdog.
* Tests: src/core/tests/test_sensor_consumer_live.py, src/api/tests/test_iot_stream.py, src/api/tests/test_live_control.py.
* Docs: docs/reference/research/2026-12-04-issue-2201-live-receiver-hang.md, README index, log.

## Validation

* api: test_iot_stream, test_live_control (170 tests) OK; core: test_sensor_consumer_live, test_sensor_consumer OK; ruff clean; api mypy clean; core mypy 3 pre-existing errors.
* Not run: SQL-backed tests (no SQL Server here), live redeploy, browser proof.

## Acceptance criteria (issue 2201, all ticked in the issue)

| Criterion | Status | Evidence |
| --- | --- | --- |
| Root cause recorded with evidence | Proven (live lock holder unproven) | Research note: logs and error codes; SQL is private so sys.dm_tran_locks was unreadable |
| Fix merged and deployed | Unproven for the new fix | Not pushed or deployed by rule; earlier build 38d458e4e0 is live and still fails intermittently |
| Three consecutive scheduled runs Succeeded | Unproven now | Four consecutive successes 22:30 to 00:00 on 2026-12-03, then failures at 00:30 to 02:00 on 2026-12-04 |
| Readings in store and employee map with timestamps | Partly proven | 1022 to 1051 receipts per successful window in logs; no store query (private SQL) and no browser proof |

## Divergences

* Witness requires artifacts inside .copilot-tracking, so a pointer research record exists there beside the docs note.
* Driver statement timeout deferred (critique).
