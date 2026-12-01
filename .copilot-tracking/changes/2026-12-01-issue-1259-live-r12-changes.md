# Issue 1259 live r12 changes (2026-12-01)

Tier: FOCUSED (test-only; `rpi-checks.py --all` not run). Refs #1259.

## Changes

* `src/core/tests/test_ranking_publication_runner.py`: `unlistable_directory` scenario (existing archive directory with mode 0) added to `UnusableArchivePathTests.scenarios`; covers verify, schedule, publish and exercise.
* `docs/reference/research/2026-12-01-ranking-archive-unusable-1259-live-r12.md`, index row and log entry.

## Validation

* 117 tests OK (`test_ranking_publication_runner`, `test_ranking_publication`); ruff check and format pass.
* Mutation (`os.listdir` OSError swallowed to `[]`): new subtest and two existing tests fail; source restored.

## Per-criterion status

| Criterion | Status | Evidence |
| --- | --- | --- |
| Distinguish creatable absence from non-directory, dangling link, stat failure | Proven | Existing tests and `check_unknown` scenarios |
| Unusable inputs report unreadable shape and unknown window | Proven | Scenarios including the new listing-step EACCES |
| Preserve absent-directory first run and path-free diagnostics | Proven | `test_absent_directory_stays_creatable_for_first_run`; path-free assertions |
| Regressions for schedule/verify/publish plus absent coverage; failure before fix | Proven | 117 tests; mutation red; ticking stays with owner |
| Original RPI, FULL receipt, independent assessment, hosted checks | Unproven | No src change so no FULL receipt applies; assessment and hosted CI need a push |
