---
title: Issue 2314 research (2026-11-28)
---

Disposition: executed. Planning Readiness: Ready. Refs #2314, #146.

## Source findings

* `infra/modules/operationalMonitoring.bicep` already holds job-failure, IoT, poison-queue and AI-limit rules, the workbook and the saved query `zava-ai-usage-by-capability-and-period`. `main.bicep` holds the two ledger digest rules.
* Infra tests already cover compile, owner and runbook anchors (`test_monitoring_alert_coverage.py`, `test_ai_alert_runbook_ownership.py`, `test_alert_runbook_signal_matrix.py`).
* Gap: `live-receiver-job.bicep` and `live-simulator-job.bicep` create the failure alert only when `failureAlertActionGroupId` is supplied. The default deployment of these templates therefore has no failure alert (live8, live10 notes recorded this).

## Live read-only evidence (2026-11-28, resource group ama)

* Metric alerts enabled on jobs `job-cutover-test-demo-audit`, `-orch`, `-load`, `job-live-receiver`, `job-live-simulator`. `job-184-bodyscan` and `job-tmp-2244r26-long` are ad-hoc jobs with no Bicep source and no rule.
* Scheduled-query rules enabled: ledger digest mismatch and verify-missing (both prefixes), `ai-limits`, `agent-tasks-poison`.
* Action group `ag-cutover-test-ops` exists. Workspace `log-cutover-test` AI usage query, run live over 7 days: chat-case-conversation, 2026-11, 476 calls, AzureCostRecord `Unknown`, UnreconciledVariance `Unreconciled, not zero`.
* The saved search itself is not installed in the live workspace (no `AI usage` entry in the saved-search list); only the query text was executed. Installing it needs a deployment of the monitoring module, not done.
* No firing, notification or deployment was performed; no resource created.

## Decision

Make the live job failure alert default to the demo action group by name so the default template deployment includes it, with an empty name as opt-out.
