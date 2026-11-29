---
title: Issue 146 changes, run 20261129T113123Z
ms.date: 2026-11-29
---

Refs #146. Focused tier (no `src/` change, nothing deployed); `rpi-checks.py` not run. Hosted CI not observed (nothing pushed).

## Changes

* `infra/modules/operationalMonitoring.bicep`: scheduled-query rule `alert-${prefix}-job-failure-events` for jobs without a per-job alert, plus `externalJobsWithAlert` parameter.
* `infra/monitoring-workbook.json`: tile `app-replica-health`.
* `infra/monitoring-runbooks.md`: entries `job-failure-events` and `app-replica-health` with owner role.
* Tests: `test_monitoring_alert_coverage.py`, `test_alert_runbook_signal_matrix.py`, `test_monitoring_workbook.py`.
* `docs/reference/research/issue-146-live12-alerts-and-replica-health-2026-11-29.md`, README index, log.

## Validation

* infra `unittest` for `test_*monitor*`, `test_*alert*`, `test_ai_obs*` and `test_runtime*`: all OK.
* `az bicep build modules/operationalMonitoring.bicep`: exit 0. `ruff check` clean; `ruff format --check` flags only pre-existing unformatted lines in two test files, left unchanged.
* New rule and tile queries executed live on `log-cutover-test` (read-only).
* Divergence: none from the plan.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Alerts cover job failures, poison queue, ledger digest, IoT | Unproven | All four classes enabled live; new rule closes the uncovered-job gap in source but is not deployed; no firing or delivery (no drills) |
| Dashboard shows availability, errors, latency, cost vs budget | Partly proven | Queries execute; availability tests absent (0 rows, replica proxy added); cost Unknown by design; no Portal render |
| Each alert has runbook entry with owner | Unproven | Proposed owner roles only; no named person; legacy rules lack owners |
| Tokenomics: AI usage beside Azure cost, variance visible | Proven (demo) | Live10 execution, unchanged |
| Already ticked criteria | Not re-proven | Unchanged |
