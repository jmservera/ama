# Plan: issue 2599 (2026-12-01)

Details: [details](../../details/2026-12-01/issue-2599-live-details.md). Tier: FULL (src changed); coordinator runs the gate.

* [x] Phase 1: exponential, capped back-off for worker failures, no-progress claims and scanner failures.
* [x] Phase 2: bounded proactive requeue of refused tasks (REQUEUE_LIMIT 3).
* [x] Phase 3: regression tests in src/api/tests/test_assistants.py.
* [x] Phase 4: research note, index and log entries.
