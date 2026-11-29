# Plan: default-on failure alert for live jobs (Refs #2314, #146)

- [x] Phase 1: edit `infra/live-receiver-job.bicep` and `infra/live-simulator-job.bicep` (see details).
- [x] Phase 2: update `infra/tests/test_monitoring_alert_coverage.py` and runbook text.
- [x] Phase 3: run infra tests, ruff, bicep build.
