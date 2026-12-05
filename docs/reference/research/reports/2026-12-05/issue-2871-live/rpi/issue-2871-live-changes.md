# Changes: issue 2871 (complete)

Files: src/core/src/zava_forward/core/telemetry.py; src/api/src/zava_forward/api/server.py; src/api/src/zava_forward/api/resident_demo/app.py; src/api/src/zava_forward/api/live_simulator.py; src/core/tests/test_telemetry.py; src/api/tests/test_live_simulator.py; docs/reference/research/2026-12-05-issue-2871-log-cost-trace-sampling.md; docs/reference/README.md; docs/reference/log.md.

Divergence from plan: the simulator already aggregated per slot; the per-message volume was Azure IoT SDK INFO from root basicConfig, so the fix caps the `azure` logger and batches slot summaries. Issue 2871 does not exist on GitHub (404).

Validation: ruff check/format clean on changed files; api mypy clean; core mypy 3 environment-baseline errors (missing OTLP exporter and azure-iot-hub stubs, unused ignore); core suite 57 failures/errors all environment-baseline (device registry, OTLP-exporter tests, install check); api suite 4831 OK.

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 10% whole-trace routine sample at root | Proven locally | RoutineSamplingTests |
| C2 AI traces 100% with children | Proven locally | test_ai_trace_is_always_kept_with_all_children |
| C3 Env var and safe default | Proven locally | ZF_OTEL_ROUTINE_SAMPLE_RATIO default 0.1 |
| C4 Simulator summaries, warnings kept, AI records unchanged | Proven locally | SlotReporterTests; diff |
| C5 Focused tests | Proven | above |
| C6 ruff and mypy | Partly | environment baseline errors only |
| C7 No push or deploy | Proven | local commit |
| Live ingestion effect | Unproven | needs deploy (forbidden) |
| AzureDiagnostics 12 GB/day | Unproven, out of scope | infra follow-up |
