# Issue 2599 r6 critique (executed once)

Verdict: approve with conditions, all applied directly.

* Equality: batched reads must give byte-identical views; keep `test_batched_views_match_the_single_task_view_including_long_history` and add a sensor-case equality check against the unbatched `detail`.
* Fail closed: any prefetch error must fall back to the per-home path, never to granted consent; consent logic stays in one function.
* Dialect: ROW_NUMBER and `IN` lists must stay within the MSSQL 2100-parameter limit (chunk homes at 100, 3 parameters each); MSSQL is not runnable locally, state that as unproven.
* Scope: no `sensor_consumer.py` edit, no meter event fields; span-only `telemetry.stage` names for new sub-stages.
* Regression test counts statements at 46 cases and bounds them by constants, not by case count.
