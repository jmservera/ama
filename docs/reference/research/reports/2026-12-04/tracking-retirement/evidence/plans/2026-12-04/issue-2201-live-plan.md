# Plan: issue 2201 receiver hang, lock and collation fix

Tier FULL (src change). No push, no PR, no Azure change.

* [x] Phase 1: collation: add COLLATE Latin1_General_100_BIN2 to the JSON_VALUE subqueries in the control guard trigger; refresh a deployed trigger that lacks it. Test.
* [x] Phase 2: overlap: HubReceiver retries SENSOR_WRITE_LOCK_BUSY in a bounded window until the deadline (counted in sql_retries). Test.
* [x] Phase 3: hang: live_receiver prints a progress line on an interval and runs a hard-deadline watchdog that exits 3 after window plus grace; HubReceiver exposes a receipt counter. Test.
* [x] Phase 4: validate with core and api unit tests, mypy, ruff; record research note, index and log entry.

Details: .copilot-tracking/details/2026-12-04/issue-2201-live-details.md
