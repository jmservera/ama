# Research: issue 2956, law-chat latency continued (demo)

Date: 2026-12-07. Research disposition: executed. Planning Readiness: Ready.
Synthetic demo data only. Issue 2956 does not exist on GitHub (`gh issue view`, REST 404), so the criteria are derived from the task goal and the 2952 profile note (`issue-2952-live-20261206T233923Z`, `docs/reference/research/reports/2026-12-06/issue-2952-law-chat-latency/README.md`).

## Criteria (derived)

* C1 Add lock-wait instrumentation to `assistants.transaction`.
* C2 Evaluate moving `dispatch_check` to a read connection.
* C3 Implement the smallest tested change that cuts the quality-evidence wait before the model call, with a regression test; metering semantics unchanged.
* C4 Law-chat answers run under 10 s on the live demo.
* C5 Local commit, not pushed.

## Findings

* `Consumption.dispatch_check` (`ai_consumption.py`) opens `port.transaction()` on every model call, between `reserve` and the network call. `assistants._transaction` runs `BEGIN IMMEDIATE`, which on both backends is the application-wide write lock, so the check queues behind every writer even though it normally writes nothing; it appends an `alert` event only when a hold applies.
* `window_use` and `meter_use` already read the ledger through `port.reading()` (a lock-free autocommit connection), so the pattern has precedent.
* `Consumption._read` holds `_cache_lock` while it queries. On MSSQL READ COMMITTED a reader blocks on uncommitted inserts of an open writer, and that writer's own `_read` needs `_cache_lock`: a cached read on a lock-free connection can invert the order (the 2952 critique finding). A read that does not take `_cache_lock` removes the inversion; the reader then waits only for the open writer to commit.
* No telemetry shows lock wait separately from the transaction span; the `db.transaction` span covers wait plus work. `Observation.annotate` has a closed attribute vocabulary (`_ANNOTATIONS` in `telemetry.py`), so a new key needs an entry there.

## Design evaluation

* Read-first `dispatch_check`: evaluate holds on `reading()` with an uncached `_fetch`; return when no hold applies; when a hold applies, repeat the whole check inside `transaction()` so the alert event is still written under the lock and the decision uses locked data. The result for any single call is the same as today; only the common no-hold path skips the queue.
* Residual race: a writer that commits between the lock-free read and the network call is not seen. The current check has the same property, because the lock is released before the network call, so no guarantee is weakened.
* Cost: an uncached read of the partition (about 0.1 s at 32,000 rows locally, per the 2952 benchmark) against waits of up to 15 s.

## Evidence limits

* C4 needs the change deployed to `ca-cutover-test-demo-api` and a quiet-system rerun. The brief authorises live Azure reads but no production change, so no deployment is done. Live proof of the cut is unavailable.
* The MSSQL blocking behaviour cannot be exercised locally (SQLite only).
