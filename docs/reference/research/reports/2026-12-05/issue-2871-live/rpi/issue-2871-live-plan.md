# Plan: issue 2871 trace sampling and simulator log aggregation

Date: 2026-12-05. Tier: FULL for review rigor (src changed); rpi-checks.py --all not run; focused local tests only.

* [x] P1 telemetry.py: routine-root sampler, `routine_sample_ratio` config (env `ZF_OTEL_ROUTINE_SAMPLE_RATIO`, default 0.1), `operation(path=...)` flag, `build_sampler`.
* [x] P2 server.py and resident_demo/app.py: pass request path to `http.server` operation.
* [x] P3 live_simulator.py: silence SDK INFO, aggregate summaries every `ZF_SIM_SUMMARY_SLOTS` slots, immediate WARNING for slots with failures/retries/skips.
* [x] P4 tests in test_telemetry.py and test_live_simulator (existing api test file) for the four required proofs.
* [x] P5 ruff check/format and mypy in src/core and src/api; run affected tests sequentially.
