# Changes r5

Tier: FULL (src change); coordinator runs the gate; rpi-checks --all not run here.

* src/core/src/zava_forward/core/ai_registry.py: `get` builds one entry (`_build`, `_task_ids`); `tasks()` unchanged in content and order.
* src/core/src/zava_forward/core/assistants.py: `_view` memoizes role-withheld values per case via `once`.
* src/api/tests/test_quality_sensors.py: `test_listing_cpu_work_is_per_case_not_per_task`.
* src/core/tests/test_ai_register_completeness.py: `get` equals `tasks()` entry.
* docs/reference/research/issue-2599-views-stage-cpu-profile-2026-12-01.md, README index, log.

Validation: src/api `test_quality_sensors` and `test_assistants` 385 tests OK (168 skipped, MSSQL); core `test_ai_*` 174 OK; epic104, demo_release, monitoring_coverage 60 OK; ruff clean; api mypy clean; core mypy 3 errors identical to baseline (missing OTLP stubs, unused ignore). Core `*regist*` glob: 34 failures and 20 errors identical at baseline (Azure SDK missing). Full core discover run reached the end with no failure lines in the visible tail; its summary line was not captured, so it is not claimed. Profile: 988,081 to 331,812 calls, 0.32 to 0.18 s.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven earlier | Earlier notes (#2650, #2656) |
| rai-metrics clean 24 h metrics | Unproven | Live blocked, persisted 14,988 over 10,000; not changed |
| Proposals under 10 s live | Unproven | Local hot path fixed; no deploy or live re-measure |
| Agents standby explained or fixed | Proven earlier (explained) | `ZF_AGENT_RESULT_ROUTE` unset |
