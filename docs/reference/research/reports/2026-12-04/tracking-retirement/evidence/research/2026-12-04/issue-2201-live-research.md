# Research: issue 2201 live receiver hang, lock and collation

Disposition: executed. Planning Readiness: Ready.

Full evidence and criteria status: docs/reference/research/2026-12-04-issue-2201-live-receiver-hang.md

Root causes:
1. Hang: SQL writes run in asyncio.to_thread with no driver statement timeout; asyncio.run waits for the executor after the deadline; no progress output.
2. SENSOR_WRITE_LOCK_BUSY is fatal in HubReceiver.on_event (only SENSOR_SQL_UNAVAILABLE is retried).
3. Collation: trigger sensor_consumer_control_guard compares g.home_id (BIN2) with JSON_VALUE(body) (database default CI_AS); stale-trigger check never refreshes a deployed trigger.

Constraint: SQL is private (public access denied), so lock holders could not be read live.
