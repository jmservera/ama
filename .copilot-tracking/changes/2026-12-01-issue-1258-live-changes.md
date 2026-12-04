# Changes: issue 1258 live (2026-12-01)

Refs #1258. Tier: focused (test-only, no src change; `rpi-checks.py --all` not run).

## Changes

* `src/api/tests/test_ranking_publication_wiring.py`: added `test_grandparent_folder_sync_failure_is_audited_as_unconfirmed_and_retry_is_sound`. A fsync fault on the archive's grandparent after the link gives 409 `committed_unconfirmed` through `/api/ranking/publish`, path-free error and audit detail, one audit entry, the record kept and verified, and a sound 200 retry.

## Validation

* `tests.test_ranking_publication_wiring`: 37 tests OK (src/api). ruff check and format: clean.
* Mutation: syncing only the first parent in `_confirmed` makes the new test fail (200 instead of 409); src restored, no src diff.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| 1 Sync new ancestors before confirming | Proven (unit, route) | core ancestor-order tests; new route test for a non-immediate ancestor |
| 2 Post-link failure is `committed_unconfirmed` | Proven (unit, route) | wiring tests including the new one |
| 3 Syscall-order regression, fails before fix | Proven (unit, mutation) | existing core tests; mutation above fails new test |
| 4 Retry, concurrency, audit, path-free 409/503, original date | Proven (unit) | 37 wiring tests OK |
| 5 Original RPI, FULL receipt, independent exact-head review, hosted checks | Unproven | needs a pushed head, a FULL receipt and hosted CI; push and `--all` are forbidden here. No real crash or live filesystem claim. Review here is self-review. |
