---
title: Issue 146 live research (2026-11-29)
ms.date: 2026-11-29
---

Disposition: executed. Planning readiness: Ready.

## Evidence

* `infra/monitoring-workbook.json` has 12 query and text tiles. Job health appears only in the title of `operation-errors-latency`, whose query reads `AppRequests` only (0 rows in the demo estate). No tile reads Container Apps job executions.
* Live workspace `log-cutover-test` (read-only Azure CLI, 2026-11-29): `ContainerAppSystemLogs` holds 54286 rows in 7 days across 47 job names. Starts are `Reason == 'SuccessfulCreate'`, completions `Reason == 'Completed'`. Failures are `Reason == 'BackoffLimitExceeded'` (21 for `job-live-receiver`) and `Log has 'has a failed container'` (21, exit code 2). `ContainerTerminated` is always `Warning`, even at exit code 0, so it is not a failure signal.
* Source job alert coverage already exists in Bicep (`operationalMonitoring.bicep`, `live-receiver-job.bicep`, `live-simulator-job.bicep`); the live gaps are deployment state, not source.

## Selected gap

Add a workbook tile for job execution health (starts, completions, failure events, last event, status) from `ContainerAppSystemLogs`, keeping Insufficient for no data, plus a runbook entry.
