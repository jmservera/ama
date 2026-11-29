---
title: Issue 146 job execution health panel and criteria check (2026-11-29)
description: New workbook tile for Container Apps job execution health, live query proof and per-criterion proven or unproven result for the synthetic demo
ms.date: 2026-11-29
ms.topic: reference
---

Refs #146. Scope: synthetic demo, resource group `ama`, desktop only, existing Azure CLI login, 2026-11-29 about 02:45 UTC. Azure calls were read-only log queries and resource listing; nothing was created or changed, so nothing needed deleting. No drill, rotation or credential read. Earlier pass: [live10](./issue-146-live10-monitoring-2026-11-26.md).

## Change

The workbook had no tile that reads job executions; the "job operation" tile reads `AppRequests`, which has 0 rows in the demo estate. `infra/monitoring-workbook.json` now has `job-execution-health`: per `JobName` it counts starts (`SuccessfulCreate`), `CompletedRuns` (`Completed`) and `FailureEvents` (`BackoffLimitExceeded` or a pod log of a failed container) from `ContainerAppSystemLogs`. `ContainerTerminated` is not used because it is always a Warning, even at exit code 0. No rows reads Insufficient. `infra/monitoring-runbooks.md#job-execution-health` records owner role, caveats and triage; `infra/tests/test_monitoring_workbook.py` covers the panel.

## Live proof

The tile query, with the time range set to 7 days, ran against workspace `log-cutover-test` and returned 46 jobs. Selected rows:

| Job | Starts | CompletedRuns | FailureEvents | Status |
| --- | --- | --- | --- | --- |
| `job-live-receiver` | 354 | 331 | 42 | Failures observed |
| `job-184-bodyscan` | 4 | 2 | 4 | Failures observed |
| `job-live-simulator` | 1360 | 1360 | 0 | No failure events in window |

The receiver count is two events per failed run (21 backoff plus 21 failed-pod events), which the tile states. This also shows the failures of `job-184-bodyscan`, which has no failure alert, on the dashboard. Not done: Portal rendering of the tile (needs an interactive Azure sign-in; the application test credentials were not used for it).

## Result per unticked criterion

| Criterion | Result | Reason |
| --- | --- | --- |
| Alerts cover job failures, poison queue, ledger digest and IoT ingestion | Unproven as a whole | Live10 found all four classes enabled; two jobs have no failure rule and no firing or delivered notification was observed (drills not authorised). This pass adds a dashboard view of job failures but no alert |
| Dashboard or workbook shows availability, errors, latency and cost against budget | Partly proven, unproven as a whole | Every query executes; errors and latency return ingress data, availability has 0 rows (no availability tests), cost is Unknown by design. Job health is now shown too. No Portal render |
| Each alert has a runbook entry with an owner | Unproven | Owners are proposed roles; no person is named (human decision). Four legacy rules lack both in live10 |
| Tokenomics: metered AI usage beside the Azure cost record, variance visible | Proven for the demo | Executed live in live10: 75 attributed calls, cost record Unknown, variance unreconciled, not zero. Unchanged here |

No box is ticked by this note.
