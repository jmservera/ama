# Plan: issue 2627 ledger read cost

1. `Consumption._read`: incremental per-instance cache (cursor, count check, thread lock).
2. `Consumption.window_use`: use a lock-free read connection when the port offers `reading()`.
3. `assistants`: add `reading()` public wrapper, index `ix_assistant_events_task (task_id, at)` in `migrate`.
4. `chat_demo_meter`: cache a failed seed for the slot for 30 s so each ask does not retry ledger writes.
5. Tests in `src/core/tests`; run core and api targeted tests, mypy, ruff.
6. Research note with per-criterion table, KB index and log, changes and review records.
