---
title: Log Analytics ingestion cost reduction, infra part (Refs #2870)
description: Measured 24 hour ingestion by table on 5 December 2026, the SQL audit minimum, table retention and Basic Logs decisions, and a per-criterion status
ms.date: 2026-12-05
---

Scope: synthetic demo, resource group `ama`, workspace `log-cutover-test`. Owner decision 2026-11-18 authorises live Azure for the demo; this note used read-only queries only and changed no Azure resource. Figures are ingestion volume, not an invoice. Issue 2870 itself could not be read from this checkout (the GitHub API returned 404), so the criteria below are the four goals in the work brief.

## Measured ingestion (24 hours, 2026-12-05)

| Table (DataType) | GB | Notes |
| --- | --- | --- |
| AzureDiagnostics | 12.145 | 11,575,473 SQL security audit rows (8.12M `RPC COMPLETED`, 3.45M `BATCH COMPLETED`), plus Foundry `RequestResponse` 6,345, `AzureOpenAIRequestUsage` 2,967, `Audit` 243, Key Vault 266 |
| AppDependencies | 2.387 | includes gen_ai spans (about 32,500 rows) |
| ContainerAppConsoleLogs | 0.487 | includes 2,796 `AI_USAGE` or `AI_LIMIT_BREACH` rows |
| AppRequests | 0.146 | |
| ContainerAppHTTPLogs | 0.047 | no AI records, no alert or workbook reader |
| AppGenAIContent | 0.009 | AI content |
| ContainerAppSystemLogs | 0.002 | read only by short window job failure alerts |

All tables were on the Analytics plan at 90 days; the workspace had no daily cap.

## Decisions and source changes

* SQL audit. `modules/sql.bicep` gains `auditBatchCompleted` (default `true`). `main.bicep` forwards `!demoSqlAuditMinimum`; the new `demoSqlAuditMinimum` parameter defaults to `false`, the guard `sqlAuditMinimumRequiresDevelopmentProfile` rejects it in the production profile, and only `main.bicepparam` (the development demo) and `parameters/dev.bicepparam` set it. With it set the audit records `SUCCESSFUL_DATABASE_AUTHENTICATION_GROUP` and `FAILED_DATABASE_AUTHENTICATION_GROUP` only. App business audit, the SQL ledger, threat protection and diagnostics categories are unchanged.
* Retention (owner change 2026-12-05: AI evidence also drops to 31 days, the included tier). In development the workspace default is now 31 days for every table, AI evidence included; production keeps 90. AI records older than 31 days in the demo workspace become eligible for removal after the change. Original worker reasoning, now superseded for development: the workspace default stayed 90 days because AzureDiagnostics (Foundry AI request records), AppDependencies (gen_ai spans) and ContainerAppConsoleLogs (AI usage markers) are shared tables. `ContainerAppHTTPLogs` and `ContainerAppSystemLogs`, which hold no AI records, take 31 days in development (`ordinaryTableRetentionDays`, 90 in production). Effect on older data: records in those two tables older than 31 days become eligible for removal after the change; SQL audit rows already in AzureDiagnostics, including old batch records, expire at 90 days, not earlier. The saving from the retention change is small (about 0.05 GB a day); the SQL audit change is the large one, since batch and RPC completion rows are about 11.6M of the roughly 12.1 GB AzureDiagnostics day.
* Basic Logs. Not adopted. `ContainerAppConsoleLogs` is the only console-only table of size, and the ledger digest alerts, the AI limit alert, the workbook and the saved AI usage query read it; scheduled query alert rules cannot query a Basic table and KQL there is restricted, and the table also holds AI usage evidence. `ContainerAppSystemLogs` feeds job failure alerts. Both stay on Analytics.
* Cost guard. `alert-${prefix}-la-ingestion` (monitoring.bicep) warns when billable ingestion over 24 hours exceeds `ingestionWarningGbPerDay` (default 5), using the operations action group and the existing budget. No `dailyQuotaGb` is set, because a cap could stop ingestion of AI audit records; a test asserts none exists in any template. Runbook entry: `LA ingestion` in `infra/monitoring-runbooks.md`.

## Validation

* `az bicep build` of `main.bicep`, `modules/monitoring.bicep` and `modules/sql.bicep`: exit 0. Compiled audit expression: `concat([auth success, auth failed], if(auditBatchCompleted, [BATCH_COMPLETED_GROUP], []))`.
* `ruff format --isolated --line-length 100 --check` on changed infra Python: clean. New and extended tests: `test_sql_entra_auditing_bicep`, `test_log_analytics_cost_bicep`; contract tests for the alert matrix, guard count, module inventory and alert descriptions updated.
* Full `infra/tests` run: 3 errors that also occur on the unmodified base (`test_container_hosting_144` import, `test_pipeline` installed API, `test_private_cutover_proof` router); the other 801 tests pass after the contract updates.

## Per-criterion status

| Criterion | Status | Evidence |
| --- | --- | --- |
| 1 Demo SQL audit records only the two authentication groups through an explicit development-only opt-out; production unchanged | Proven in source and compiled template | Tests, guard, compiled expression. Not applied live: no deployment was authorised, so the live volume drop is not measured |
| 2 Retention 31 days in development for all tables including AI evidence (owner change); production 90 | Proven in source | Tests assert only the two non-AI tables change. Live table creation or what-if not run (no deployment) |
| 3 Basic Logs assessed, only where alerts, queries and AI evidence work | Proven (no table switched, reasons recorded) | Alert and workbook queries on `ContainerAppConsoleLogs` and `ContainerAppSystemLogs` |
| 4 Budget and ingestion warning, no daily cap | Proven in source | Alert resource, runbook entry, no-cap test. Alert firing not exercised live |
| Reduction in measured ingestion | Unproven for the demo | Needs a deployment of this branch and a later 24 hour measurement |
