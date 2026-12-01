# Changes: issue 2599 (Refs #2599)

Disclosure: the source edit and its tests were drafted during research to confirm the diagnosis, before the implement-start witness call; the record and witness followed. Tier FULL (src changed); the coordinator runs the gate; `rpi-checks.py --all` was not run.

## Files

* src/core/src/zava_forward/core/assistants.py: `_bounded_delay`, `BACKOFF_CAP`, worker and scanner back-off, `_requeue_budget`, `REQUEUE_LIMIT`.
* src/api/tests/test_assistants.py: three regression tests.
* docs/reference/research/issue-2599-sql-write-lock-retry-storm-2026-12-01.md, docs/reference/README.md, docs/reference/log.md.

## Validation

* Targeted: test_assistants, test_continuity, test_assistant_release, test_assistant_restart_non_replenishment, test_ai_consumption_api: 375 tests OK (107 skipped).
* New tests fail without the fix (two assertion failures, one error on the missing constant).
* src/api mypy clean; src/core mypy shows the same 6 pre-existing errors with and without the change; ruff check clean on assistants.py.
* Not run: browser checks, deploy, hosted CI, `rpi-checks.py --all`.

## Acceptance criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven in code and tests; live effect unproven | Research note; regression tests; SQL firewall blocked the live event-kind breakdown |
| rai-metrics returns clean 24 h metrics without weakening audit reconciliation | Unproven | Needs a deploy, then up to 24 h; ledger and MAX_CHECKPOINT untouched |
| Proposals endpoint under 10 s live | Unproven | Live samples 5.6 to 20.6 s before the fix; no deploy authorised |
| Agents standby explained or fixed | Proven (explained) | ZF_AGENT_RESULT_ROUTE unset live; standby branch in agents worker.py |
