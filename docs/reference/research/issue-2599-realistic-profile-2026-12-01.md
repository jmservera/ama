---
title: Issue 2599 live-size profile of the proposals listing and the out-of-scope visibility scan (2026-12-01)
description: A 50-task, 46-case synthetic dataset built with the repository generators, the cProfile hot function, the fix, regression tests, span-only sub-stages and a per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo; local profile only. Nothing was deployed or changed in Azure and no private dataset was read. Refs #2599. Follows [the SQL round-trip note](./issue-2599-views-stage-sql-roundtrips-2026-12-01.md) and [the CPU profile](./issue-2599-views-stage-cpu-profile-2026-12-01.md). Live starting point (revision 0000277, owner brief): GET proposals 26 to 28 s, `listing.views` 99 percent, no dependency span inside it, so the time is in process, while the 20-task seed profiled at 0.18 s. `sensor_consumer.py` is untouched.

## Dataset

[live_profile.py](./issue-2599-realistic-profile-2026-12-01/live_profile.py) builds the data from the repository generator `support/synthetic-data/retrofit-flow/zava-forward-year-one/generator/build_mvp_dataset.py` (seed 20260901, as-of 2026-10-13, the fictional register from `src/core/tests/test_generated_dataset.py`): 980 synthetic cases, of which the first 46 open cases are loaded. It enqueues and executes 50 tasks with the repository test provider: 18 funding-evidence, 18 assessment-preparation, 11 quality-evidence (sensor homes with granted controls and readings) and 3 works-resident-coordination, four cases holding two tasks. Run from `src/api` with `PYTHONPATH=src:tests:../core/src:../agents/src:../core/tests:../agents/tests`, adding `--execute --cprofile`.

The listing JSON is 412 KB locally against 875 KB live, so the live case bodies are larger; the local run reproduces the shape (cases by cases work), not the absolute live seconds.

## Hot function

| Measure (`Assistants._listing`, Programme Manager) | Before | After |
| --- | --- | --- |
| Wall time, no profiler | 1.76 s | 0.47 s |
| cProfile total | 6.70 s | 1.75 s |
| Function calls | 25.9 million | 6.6 million |
| `projection.withheld_scope_values` cumulative | 5.85 s (46 calls, 87 percent) | 0.80 s |
| `_collect_case_strings` frames | 870,586 | 165,486 |
| SQL statements | 51 | 51 |

`withheld_scope_values` is called once per case from `_view`. Each call re-collected and re-normalised the strings of every other case in `store.cases` to find sensitive out-of-scope values, which depends on the user and the stored cases, not on the scope: cases times cases work (2,484 top-level scans for 46 cases; 460 now). The 20-task, five-case seed performed 20 such scans, which is why it looked cheap. Raw profiles: [before](./issue-2599-realistic-profile-2026-12-01/profile-before.txt) and [after](./issue-2599-realistic-profile-2026-12-01/profile-after.txt).

## Fix

* `projection.out_of_scope_values(store, user)` computes the sensitive values of every case once; `withheld_scope_values(..., out_of_scope=None)` takes it and screens it against the scoped visible text. Substring containment tests the newline-joined visible values, equal to the old `any(nv in vis ...)` because normalised text has single spaces only.
* `Assistants._view` computes the index once in the per-listing memo, so it never outlives a request. Other callers are unchanged and build the index on demand.
* Remaining cost: `withheld_case_values` runs twice per case (listing role values and scope values, 1.1 s under the profiler), left as a follow-up because the two inputs are not provably identical.

## Span-only sub-stages

Inside `listing.views`, `telemetry.stage` now also emits `listing.views.authorize`, `.snapshot`, `.sensors`, `.visibility` (role and scope values) and `.guard` (output screening). They are span names only: no meter instrument, no event field, and the vocabulary stays closed in `telemetry.StageName`. After a gated deploy, App Insights dependency spans give per-function live timing.

## Regression tests

* `ListingReadCount.test_out_of_scope_case_values_are_scanned_once_per_listing`: one index call and at most 552 top-level case scans for 46 cases (2,484 before the fix).
* `ListingReadCount.test_indexed_scope_values_equal_the_scan_of_every_other_case`: the indexed result equals a verbatim copy of the old per-call scan for a staff user and a contractor, including a substring case.
* `test_telemetry.test_listing_views_sub_stages_are_span_only_names`.

## Validation

* `src/api` `test_quality_sensors` and `test_assistants`; `src/core` `test_telemetry` (2 errors from the missing OTLP exporter, identical at baseline); ruff and mypy as in CI. SQLite only; Azure SQL was not exercised.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven earlier, unchanged | [Retry storm](./issue-2599-sql-write-lock-retry-storm-2026-12-01.md), [listing lock note](./issue-2599-listing-write-lock-live-2026-12-01.md) |
| rai-metrics returns clean 24 h metrics | Unproven | Last live read: `blocked`, persisted 13,955 over 10,000 on 0000277; rows leave the 24 h window on their own and no pruning or cap change is allowed; not re-read here |
| Proposals endpoint under 10 s live | Unproven | Hot function fixed locally (1.76 s to 0.47 s at 412 KB); needs a gated deploy and live re-measure, not done |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset |
