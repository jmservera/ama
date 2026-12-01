# Issue 2599 r5 research: listing.views CPU hot path

Disposition: executed. Planning Readiness: Ready. Refs #2599. `sensor_consumer.py` untouched.

Prior evidence: docs/reference/research/issue-2599-live-stage-split-revision-0000275-2026-12-01.md (live `listing.views` 99.6 percent of 29 to 32 s, CPU about 1 vCPU, no SQL spans).

## Method

cProfile of `AssistantService._listing` on the `ListingReadCount` seed (src/api/tests/test_quality_sensors.py; 20 tasks, the base fixture has only five cases; the 50-task live page cannot be seeded without new fixtures). Output: evidence dir `profile-before.txt`.

## Findings (0.30 s wall, 20 tasks, 988k function calls)

* `ai_registry.get()` rebuilds the whole registry (`tasks()`, 14 entries, each with a `monitoring_coverage.task_declaration` deepcopy) to return one entry: 40 calls, 560 `_entry` builds, 0.128 s cumulative (43 percent).
* `projection.withheld_scope_values` plus `withheld_case_values` run per task in `_view` although they depend only on user and case: 20 calls, 0.096 s (32 percent), mostly `_collect_case_strings`, `normalize_visibility_text` and case deepcopy in `project_case_visibility`.
* `continuity.epoch_current` 0.065 s (22 percent, overlaps the registry cost via `record_task`).
* JSON and regex are not hot.

## Fix candidates

1. `ai_registry.get` builds only the requested entry (same content, no behaviour change).
2. Memoize the role-withheld values per case in the listing memo.

## Limits

Live cases are larger than the seed, so absolute times differ; call counts and relative shares carry over. Live latency can only be re-measured after a gated deploy, which is out of scope.
