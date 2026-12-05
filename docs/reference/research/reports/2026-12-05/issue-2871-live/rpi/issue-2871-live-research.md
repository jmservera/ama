# Research: issue 2871 Log Analytics cost reduction (application part)

Date: 2026-12-05. Research disposition: executed. Planning Readiness: Ready.

## Scope

* Issue #2871 does not exist in jmservera/ama (GitHub API 404 on 2026-12-05); the worker brief is the acceptance source. No issue checkboxes exist to tick.
* Acceptance criteria taken from the brief: (C1) 10% whole-trace sample for routine traffic, decided at the root; (C2) AI workflow traces kept at 100% including reference, database, model and tool children; (C3) configurable env var, safe default; (C4) simulator per-success console messages replaced by periodic aggregates, warnings and failures kept, AI_USAGE, AI_LIMIT_BREACH and audit records unchanged; (C5) tests for AI kept, routine 10% deterministic, failures logged, summaries emitted; (C6) ruff and mypy clean; (C7) no push or deploy.

## Live evidence (workspace `log-cutover-test`, read-only KQL, 2026-12-05)

* 24h Usage by table (GB): AzureDiagnostics 12.15, AppDependencies 2.39, ContainerAppConsoleLogs 0.49, AppRequests 0.15, ContainerAppHTTPLogs 0.05, AppMetrics 0.03.
* AzureDiagnostics is the largest table and is outside this application change (resource diagnostic settings, infra). Flagged as a follow-up.
* Console logs, 3h window, by message prefix (KB): API JSON logs 2813 (5285 lines); `azure.iot.device.common.mqtt_transport` 2068 (18704 lines); `azure.iot.device.iothub.aio.async_client` 1696 (18704); `abstract_client` 700 (7014); `pipeline` 518 (4676). The simulator already prints one aggregate line per slot, so the per-success lines are the Azure IoT SDK INFO records, enabled because `live_simulator.main` calls `logging.basicConfig(level=INFO)` on the root logger.

## Code findings

* `telemetry.initialize` uses `ParentBased(TraceIdRatioBased(config.sample_ratio))`, a single global ratio (default 1, env `ZF_OTEL_SAMPLE_RATIO`). Lowering it would also drop AI traces.
* Root spans: `http.server` (api `server.py` parse_request, resident_demo `app.py` `_route`) with `root=True`; background `reference.read`, `db.transaction` and `stage` spans can also start without a parent. AI roots are `invoke_workflow` (span `invoke_agent <capability>`) and `chat`. Children (reference, db, model, tool) inherit through ParentBased.
* The path is unknown to the span at start for `http.server`; AI endpoints are `/api/chat*`, `/api/assistants*`, `/api/ai/*`, `/api/briefing`, resident `POST /demo/assistant`.
* `live_simulator._report` logs every slot at INFO (one line per 60 or 300 s). Warnings and errors use `LOG.warning` and `LOG.error`.
* `AI_USAGE` and `AI_LIMIT_BREACH` live in `ai_consumption.py` and `diagnostic_logging.py`; untouched.

## Design chosen

* A root-only sampler: a root span flagged `zf.routine` is sampled at `routine_sample_ratio` (default 0.1, env `ZF_OTEL_ROUTINE_SAMPLE_RATIO`); any other root uses the existing `sample_ratio`; spans with a parent follow the parent (ParentBased), so one decision covers the whole trace.
* `operation()` flags routine roots: `reference.read`, `db.transaction`, and `http.server` GET/HEAD whose path is not an AI path (new optional `path` argument).
* Simulator: cap `azure` SDK loggers at WARNING; aggregate slot reports into one INFO line per `ZF_SIM_SUMMARY_SLOTS` slots (default 6); any slot with failures, retries or skips still logs at once at WARNING.
