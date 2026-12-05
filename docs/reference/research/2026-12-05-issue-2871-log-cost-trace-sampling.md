---
title: Issue 2871 Log Analytics cost, trace sampling and simulator log cap
description: Live Log Analytics measurements, a root-span routine trace sampler, the live simulator console log cap and a per-criterion proof table, 5 December 2026
ms.date: 2026-12-05
---

Refs #2871. Synthetic demo only. GitHub issue 2871 returned 404 on 2026-12-05 in jmservera/ama, so the acceptance criteria below come from the owner's brief for this task and none could be ticked on an issue. Read-only KQL ran against workspace `log-cutover-test` in resource group `ama`; no Azure change and no deploy was made, and nothing was pushed.

## Live measurements (24h, 2026-12-05)

| Table | GB |
| --- | --- |
| AzureDiagnostics | 12.15 |
| AppDependencies | 2.39 |
| ContainerAppConsoleLogs | 0.49 |
| AppRequests | 0.15 |

AzureDiagnostics is the largest table and comes from resource diagnostic settings, which this application change does not touch. It is the next lever and needs an infrastructure decision.

Console logs over 3 hours: the API JSON log lines were 2813 KB (5285 lines); four `azure.iot.device` loggers (`mqtt_transport`, `async_client`, `abstract_client`, `pipeline`) added about 4982 KB in 49098 lines. The simulator already wrote one aggregate line per slot, so the repetitive per-message output was the IoT SDK at INFO, enabled by `logging.basicConfig(level=INFO)` on the root logger.

## Change

* `telemetry.build_sampler(sample_ratio, routine_ratio)`: `ParentBased` with a root sampler. A root span flagged `zf.routine` uses `ZF_OTEL_ROUTINE_SAMPLE_RATIO` (default `0.1`, validated to 0..1); every other root, including `invoke_workflow` and `chat`, keeps the existing `ZF_OTEL_SAMPLE_RATIO` (default 1). Children follow their parent, so a trace is kept or dropped whole.
* `operation()` flags `reference.read`, `db.transaction` and `http.server` GET or HEAD requests whose path is not an AI path (`/api/chat`, `/api/assistants`, `/api/ai`, `/api/briefing`, `/demo/assistant`). The flag is a span attribute only and never reaches metric attributes. Both HTTP servers pass the request path.
* `live_simulator`: the `azure` logger is capped at WARNING; `SlotReporter` prints one INFO summary per `ZF_SIM_SUMMARY_SLOTS` slots (default 6, range 1 to 1440) and logs any slot with a failure, skip or retry at once at WARNING. `AI_USAGE`, `AI_LIMIT_BREACH` and consumption records are untouched.

## Validation

* `src/core`: `ruff check` and `ruff format --check` on changed files clean; `mypy` reports only three errors that exist without this change (the OTLP exporter and `azure-iot-hub` stubs are not installed in this environment, plus one unused ignore in `device_provision.py`).
* `src/api`: `ruff check` clean on changed files, `mypy` clean (399 files).
* `test_telemetry.py` (new `RoutineSamplingTests`), `test_live_simulator.py` (new `SlotReporterTests`) pass. Full core suite: 4672 tests, 57 failures or errors, all in `test_device_registry_azure`, two OTLP-exporter tests in `test_telemetry` and one `test_discovery_assistant_demo` install check; the last two groups fail identically with the change stashed, and the registry tests fail on the missing `azure-iot-hub` package. Full api suite: 4831 tests OK (705 skipped).
* Not run: `rpi-checks.py --all`, any deployment, any post-deploy Log Analytics re-measure.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 10% whole-trace sample for routine traffic, decided at the root | Proven locally | `test_routine_root_is_sampled_at_the_ratio_deterministically` (100 of 1000 evenly spaced trace ids) and `test_a_sampled_routine_trace_keeps_every_child_and_a_dropped_one_none` |
| C2 AI workflow traces kept at 100% with children | Proven locally | `test_ai_trace_is_always_kept_with_all_children` with routine ratio 0: 300 of 300 spans kept, including GET `/api/ai/meter` |
| C3 Configurable env var, safe default | Proven locally | `ZF_OTEL_ROUTINE_SAMPLE_RATIO`, default 0.1, invalid values refused (`test_routine_ratio_default_and_validation`) |
| C4 Per-success console messages replaced by periodic summaries; warnings and failures kept; AI_USAGE, AI_LIMIT_BREACH and audit unchanged | Proven locally | `SlotReporterTests`; `git diff` touches none of `ai_consumption.py` or `diagnostic_logging.py` |
| C5 Focused tests for the four proofs | Proven | Tests listed above |
| C6 ruff and mypy per modified project | Partly | Clean for changed files; three mypy errors in core are environment baseline |
| C7 No push, no deploy | Proven | Local commit only |
| Effect on live ingestion (GB per day) | Unproven | Needs a deploy, which the brief forbids; re-measure AppDependencies and ContainerAppConsoleLogs after the next release |
| AzureDiagnostics 12.15 GB per day | Unproven, out of scope | Infrastructure diagnostic settings, follow-up |
