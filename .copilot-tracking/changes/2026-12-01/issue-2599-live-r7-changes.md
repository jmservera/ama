# Changes r7

Tier: FULL (src change). The coordinator runs the gate; `rpi-checks.py --all` not run here. `sensor_consumer.py` untouched; no meter instrument or event field.

## Planned and made (written before the source edit)

* `src/core/src/zava_forward/core/projection.py`: `out_of_scope_values(store, user)` computes the sensitive out-of-scope values once; `withheld_scope_values` takes it as an optional `out_of_scope` argument and tests substrings on the newline-joined visible values.
* `src/core/src/zava_forward/core/assistants.py`: `_view` memoises the index per listing; span-only stages under `listing.views`.
* `src/core/src/zava_forward/core/telemetry.py`: `StageName` gains `listing.views.authorize`, `.snapshot`, `.sensors`, `.visibility`, `.guard`.
* `src/api/tests/test_quality_sensors.py`: scan-count regression and equivalence tests; clones added to `store.cases`.
* `docs/reference/research/issue-2599-realistic-profile-2026-12-01.md` plus evidence folder, README index, log.

## Result

See the research note: 50 tasks over 46 cases, wall 1.76 s to 0.47 s locally; `withheld_scope_values` 5.85 s of 6.70 s under cProfile before.

* `src/core/tests/test_telemetry.py`: sub-stage names are span-only.

## Validation

* api `test_quality_sensors` 202 tests OK (94 skipped) and `test_assistants*` 191 OK (74 skipped); related core and api suites (withheld scan, data protection, payload spy, consumption, task queues, provenance, regulatory chat API) 178 OK; `test_live_doc_links` OK.
* ruff check and format clean in `src/core` and `src/api`; api mypy clean; core mypy 3 errors identical to baseline (OTLP stubs, unused ignore); core `test_telemetry` 2 errors identical at baseline (OTLP exporter missing), new test passes.
* New regression test failed before the fix (2,484 top-level scans against a bound of 552). SQLite only; Azure SQL not exercised. Full core and api suites not run in this worktree (coordinator gate).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven earlier | Notes for #2650 and #2656 (`issue-2599-sql-write-lock-retry-storm-2026-12-01.md`) |
| rai-metrics returns clean 24 h metrics | Unproven | Last live read (0000277, sibling note) `blocked`, persisted 13,955 over 10,000; clearing needs rows to leave the 24 h window; no pruning or cap change allowed; not re-read here |
| Proposals endpoint under 10 s live | Unproven | Hot function found and fixed locally (1.76 s to 0.47 s at 412 KB); live needs a gated deploy and re-measure, not done |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset; owner decision |
