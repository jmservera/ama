---
title: Issue 2201 live receiver hang, lock and collation failures
description: Live evidence and root causes for the failing job-live-receiver runs on 2026-12-03 and 2026-12-04, with the per-criterion proof status
ms.date: 2026-12-04
---

Issue #2201 asked why `job-live-receiver` (cron `*/30 * * * *`, `replicaTimeout` 1620 s, args `--seconds 1500 --events 100000`, resource group `ama`) failed. Its four acceptance boxes are already ticked from the 2026-11-21 fix. This note records the new failures seen on 2026-12-03 and 2026-12-04, the root causes found in the code, and what could and could not be proven. All data is synthetic.

## Live evidence

Source: `az containerapp job execution list` and the Log Analytics table `ContainerAppConsoleLogs` of `log-cutover-test`, retrieved 2026-12-04 02:20 to 02:25 UTC. All runs used image build `38d458e4e0`.

| Window (UTC) | Result | Console output |
| --- | --- | --- |
| 2026-12-03 18:30 to 21:00, 22:30 to 00:00 | Succeeded after about 25 min | `receipts=1022` to `1051` |
| 21:30, 22:00, 00:30, 01:00, 01:30 | Failed | `Cannot run: SENSOR_WRITE_LOCK_BUSY` after 8 to 23 min |
| 01:00:56 manual `alfbpeo` | Failed | `ZF_STORE=mssql needs ZF_SQL_SERVER ...` (ad hoc execution without settings) |
| 01:06 manual `ky7m36r` | Failed | traceback from `python -c` (`<string>`) through `mssqlstore._run`: `Cannot resolve the collation conflict between "Latin1_General_100_BIN2" and "SQL_Latin1_General_CP1_CI_AS"` |
| 02:00 `29939160` | Failed, no `endTime` | only the `build: commit=...` line, nothing else |

The SQL server `sql-cutover-test-rzsrg` has public network access denied, so the lock holders (`sys.dm_tran_locks`) could not be read from this machine (connection refused with the "Deny Public Network Access" reason). Opening the firewall was out of scope. The cause of the hang is therefore established from the code and the log signature, not from a live SQL session dump.

## Root causes

1. Hang with no output. `HubReceiver.on_event` runs each SQL write with `asyncio.to_thread`. `_bounded` stops awaiting at the window deadline, but the worker thread keeps running inside the driver, which has no statement timeout (`_Conn._run`). `asyncio.run` then waits for the default executor to finish before `main` can print `receipts=` or return, so a stuck write holds the process until the platform kills it at `replicaTimeout`. The receiver also prints nothing between the build line and the final `receipts=` line, so a stuck run is indistinguishable from a healthy one.
2. `SENSOR_WRITE_LOCK_BUSY` from overlap. `sp_getapplock` waits 15 s. In `iot_stream.HubReceiver.on_event` only `SENSOR_SQL_UNAVAILABLE` is retried; a busy lock (another receiver, the manual probes above, or a hung predecessor still holding `zavaforward_write`) raises through `failure` and ends the whole run. The BEGIN statement fails before any write, so repeating it is safe.
3. Collation conflict. The trigger `sensor_consumer_control_guard` compares `g.home_id` (`NVARCHAR(128) COLLATE Latin1_General_100_BIN2`) with `JSON_VALUE(body, '$.home_id')` of the control body column, whose collation is the database default `SQL_Latin1_General_CP1_CI_AS`. Two implicit collations conflict (SQL error 468). The `ky7m36r` traceback came from an ad hoc `python -c`, so the exact statement is not in the logs; the trigger is the only column-to-column comparison with mixed collations in `sensor_consumer.py`. The stored-trigger check only looks for `assistant_dispatch_gate`, so a deployed trigger without the fix would never be refreshed.

## Acceptance criteria

The issue's four criteria are ticked. Re-proof for the demo:

* Root cause recorded with evidence: proven above (logs, error codes), except the live lock holder, which is unprovable because SQL is private.
* Fix merged and deployed, three consecutive scheduled runs Succeeded: run history shows four consecutive successes (22:30 to 00:00), but also later failures. The new fix in this branch is not deployed (no push, no image build by the owner's rules for this task), so this cannot be proven for the new code.
* Readings in the store and employee map with timestamps: 1022 to 1051 receipts per successful window are recorded in the logs. A browser proof of the employee map was not run for this change because no web or data-path code visible to the map changed.

## Fix on this branch (not deployed)

* Collation: the guard trigger now applies `COLLATE Latin1_General_100_BIN2` to both `JSON_VALUE` subqueries, and `ensure_control_guard` replaces a deployed trigger that lacks it. Test: `ControlGuardCollationTests`.
* Lock: a bounded window retries `SENSOR_WRITE_LOCK_BUSY` until the window ends (counted in `sql_retries`); an unbounded run keeps it fatal. Tests in `test_iot_stream.py`.
* Hang: `live_receiver` prints `progress elapsed=.. receipts=.. sql_retries=..` every 60 s and a watchdog exits with code 3 and `error_type=RECEIVER_HARD_DEADLINE` at window plus 60 s. Tests in `test_live_control.py`.
* Validation: `src/api` `test_iot_stream` and `test_live_control` (170 tests) and `src/core` `test_sensor_consumer_live` and `test_sensor_consumer` pass; ruff passes. `mypy` in `src/core` reports 3 errors that also occur without these changes (missing OpenTelemetry stubs and an unused ignore).
* Not done: a driver-level statement timeout in `_Conn` (shared with the application store) is a follow-up.
