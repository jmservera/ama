---
title: Issue 146 job failure-event alert, replica health tile and criteria check (2026-11-29, pass 12)
description: New workspace-wide job failure-event alert rule and app replica health workbook tile for the synthetic demo, live query proof and per-criterion proven or unproven result
ms.date: 2026-11-29
ms.topic: reference
---

Refs #146. Scope: synthetic demo, resource group `ama`, desktop only, existing Azure CLI login, about 11:35 UTC on 2026-11-29. Azure calls were read-only (alert listing and log queries); nothing was created, deployed or changed, so nothing needed deleting. No drill, rotation or credential read. Earlier pass: [live11](./issue-146-live11-job-health-2026-11-29.md).

## Change

* `infra/modules/operationalMonitoring.bicep`: scheduled-query rule `alert-${prefix}-job-failure-events`. It counts `ContainerAppSystemLogs` failure events (`BackoffLimitExceeded` or a pod log of a failed container) for any job in the workspace that has no per-job rule, so jobs created outside the Bicep (live11 found `job-184-bodyscan`) are no longer silent. Jobs with their own rule (module job list plus `externalJobsWithAlert`, default the live receiver and simulator) are excluded to avoid double paging. Same candidate gate, severity 2, 15 minute cadence and Action Group as its siblings; disabled unless `enableCandidateMonitoringAlerts` and an approval reference are set.
* `infra/monitoring-workbook.json`: tile `app-replica-health` (per app: starts, probe failures, terminations) beside the availability tile, which returns no rows while no availability tests exist. It is a proxy, not an SLO.
* `infra/monitoring-runbooks.md`: entries `job-failure-events` and `app-replica-health` with owner role.
* Tests: `test_monitoring_alert_coverage.py` (new rule owner, anchor and exclusion test), `test_alert_runbook_signal_matrix.py` (matrix), `test_monitoring_workbook.py` (tile columns).

## Live proof

Alert inventory (`az monitor metrics alert list` and `az monitor scheduled-query list`, group `ama`): all four required classes are enabled in the live estate: job failure (orchestrator, audit, load, live receiver, live simulator), poison queue (`alert-cutover-test-agent-tasks-poison`), ledger digest (mismatch and verify-missing, two prefixes) and IoT (ingress throttle, dropped, invalid, orphaned).

Rule query, run against workspace `log-cutover-test` over 7 days with the five jobs that have a per-job alert excluded, returned failure events for jobs that no rule covers:

| Job | Failure events |
| --- | --- |
| `job-demo2138-probe` | 6 |
| `job-tmp-probe-2061` | 4 |
| `job-184-bodyscan` | 4 |
| `job-114-reverify2` | 3 |
| `job-tmp-sampler2191b` | 2 |

Tile query, 7 days:

| App | Starts | ProbeFailures | Terminations | Status |
| --- | --- | --- | --- | --- |
| `ca-cutover-test-demo-api` | 344 | 8679 | 37 | Probe failures observed |
| `ca-resident-demo` | 39 | 95 | 0 | Probe failures observed |
| `ca-cutover-test-demo-agents` | 4 | 0 | 0 | No probe failures in window |

The probe-failure volume is unexplained and not investigated here. Not done: deploying the new rule (it would change the live estate; the demo alerts were deployed from earlier source), a firing or delivered notification (drills not authorised) and a Portal render of the tile (needs an interactive Azure sign-in).

## Result per unticked criterion

| Criterion | Result | Reason |
| --- | --- | --- |
| Alerts cover job failures, poison queue, ledger digest and IoT ingestion | Unproven as a whole | Rules for all four classes exist and are enabled live and the new source rule closes the uncovered-job gap, but it is not deployed, and no firing or delivery was observed (no drills) |
| Dashboard or workbook shows availability, errors, latency and cost against budget | Partly proven, unproven as a whole | Queries execute live; availability-test tile has 0 rows, now backed by a replica-health proxy; cost is Unknown by design; no Portal render |
| Each alert has a runbook entry with an owner | Unproven | Every rule, including the new one, has an entry with a proposed owner role; no person is named (human decision) and four legacy rules lack owners in the live descriptions |
| Tokenomics: metered AI usage beside the Azure cost record | Proven for the demo | Unchanged from [live10](./issue-146-live10-monitoring-2026-11-26.md) |

No box is ticked by this note.
