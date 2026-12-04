---
title: Issue 2314 alert rules, runbook owners and AI usage saved query evidence
description: Per-criterion evidence for issue 2314 on the synthetic demo, gathered 2026-11-30
ms.date: 2026-11-30
---

Scope: synthetic demo, resource group `ama`, read-only Azure CLI queries, no deployment and no drills.

## Evidence

* `az bicep build --file infra/main.bicep --stdout` and `infra/modules/operationalMonitoring.bicep` both exit 0 (Bicep CLI 0.48.1).
* The compiled main template contains metric alerts for job failures (`alert-<job>-failed`), scheduled query rules `job-failure-events`, `agent-tasks-poison`, `ledger-digest-mismatch`, `ledger-verify-missing`, `ai-limits`, and a `savedSearches` resource `zava-ai-usage-by-capability-and-period`.
* Every compiled alert description carries `Owner:` (proposed role, appointment pending) and `Runbook:` with an anchor in `infra/monitoring-runbooks.md`.
* `az monitor metrics alert list -g ama` and `az monitor scheduled-query list -g ama` show the job, ledger digest and agent-tasks poison rules deployed and enabled from earlier owner-authorised work.
* `az monitor log-analytics workspace saved-search list -g ama --workspace-name log-cutover-test` shows no Zava saved query deployed. It was not deployed because this task does not change the estate.

## Criteria

| Criterion | Status | Basis |
| --- | --- | --- |
| Bicep alert rules compile and are covered by an infra test | Proven | Compile exit 0; `CompiledMainTemplateTests` in `infra/tests/test_monitoring_alerts.py` compiles main.bicep and checks each rule class |
| Each alert has a runbook entry with an owner | Proven in source | Compiled descriptions name owner and runbook; anchors resolved by existing tests. Owners are proposed roles; actual appointment is a human action |
| Saved query shows AI usage by capability and period with unreconciled variance visible | Proven in source, unproven live | Compiled query groups by Capability, Period and emits UnreconciledVariance; not deployed to the workspace, so no live result |
| Deployment to Azure stays an owner-authorized action | Proven | No deployment run by this change; tests only compile |
