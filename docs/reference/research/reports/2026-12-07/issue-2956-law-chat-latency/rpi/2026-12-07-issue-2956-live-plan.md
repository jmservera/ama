# Plan: issue 2956 (tier FULL: src/core changes)

Classification: source change, so tier FULL per the brief; the coordinator runs the gate, `rpi-checks.py --all` is not run here. Local checks: targeted core tests, mypy and ruff in `src/core`.

* [x] P1 Lock-wait instrumentation: in `assistants.transaction`, time the span from entry to the acquired `BEGIN IMMEDIATE` and annotate `lock_wait_ms` (new `zf.db.lock_wait_ms` count in `telemetry._ANNOTATIONS`).
* [x] P2 Read-first `dispatch_check`: evaluate the holds on `port.reading()` with an uncached `_fetch`; return when none applies; otherwise run the existing locked check unchanged. Share the hold logic in one helper so both paths decide identically.
* [x] P3 Tests: the no-hold path opens no `transaction()` and writes no event; a hold still writes the alert and raises `DispatchHeld`; the lock-wait attribute is recorded.
* [x] P4 Run targeted tests, mypy, ruff; record the criteria table; commit.

Details: [details](../details/2026-12-07-issue-2956-live-details.md).
