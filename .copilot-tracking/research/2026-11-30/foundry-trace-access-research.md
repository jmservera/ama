<!-- markdownlint-disable-file -->
---
description: Investigate Application Insights authorization and reproducible Foundry monitoring configuration
ms.date: 2026-11-30
---

# Task Research: Foundry trace access

| Field | Value |
| --- | --- |
| Date | 2026-11-30 |
| Researcher | RPI Research |
| Output mode | convergence |

## Executive Summary

The CLI reproduces the exact error while authenticated as subscription Owner. Application Insights public queries are disabled; its linked workspace accepts the same caller's query and returns zero traces. The project-managed-identity connection is configured correctly, but its identity has no role assignments. A query-network correction and a scoped ingestion grant are separate repairs.

## What You May Not Know

Project managed identity authenticates trace ingestion, not the person viewing traces. Giving that identity a reader role would not repair the observed Owner query failure.

## Findings

### Public query policy reproduces the reported failure

Application Insights appi-cutover-test rejects `traces | summarize count()` with the user's exact InsufficientAccessError. The authenticated caller already has subscription Owner and workspace Log Analytics Contributor. Workspace AppTraces queries succeed, returning zero rows. Application Insights public queries are Disabled; workspace public queries are Enabled.

* Questions: Q1, Q2.
* Evidence state: evidence-backed finding.
* Evidence: W1 live Azure CLI reads and query probes; W3 private-link access documentation.
* Confidence and limits: high that additional user RBAC is unnecessary; the network-policy repair must still be proven with the same query.

### The connection lacks its required ingestion assignment

The sole AppInsights connection appicutovertestcm52j5 targets appi-cutover-test and uses ProjectManagedIdentity. The project has a system-assigned identity but no role assignments. Microsoft requires Monitoring Metrics Publisher on the connected Application Insights resource.

* Questions: Q1-Q3.
* Evidence state: evidence-backed finding.
* Evidence: W1 deployed connection and assignment reads; W2 current Foundry Entra ingestion documentation; C1 Foundry module.
* Confidence and limits: high for the missing assignment. Both ingestion endpoints are private-only; role creation alone does not prove telemetry ingestion.

### Bicep omits the monitoring connection and its role

The Foundry module creates account/project/model/user roles and diagnostic settings, but no AppInsights connection or project publisher role. The monitoring module ties both query and ingestion to the general public-network flag; the demo guard forbids that general flag.

* Questions: Q3.
* Evidence state: evidence-backed finding.
* Evidence: C1, C2.
* Confidence and limits: source is directly verified. A separate explicit demo-only query exception can preserve private ingestion and all other backing-service defaults.

## Recommendation and Alternatives

Select an explicit demo-only public monitoring-query exception, retaining Entra authorization and private ingestion. Grant only Monitoring Metrics Publisher to the project identity at the Application Insights resource. Declare the AppInsights/ProjectManagedIdentity connection in Bicep, with a configurable connection name so the existing singleton can be adopted.

Do not add a reader grant to the project identity or the current Owner. Do not enable the general allowPublicNetworkAccess switch. Public ingestion remains out of the repair unless evidence and explicit owner direction require it.

## Scope and Questions

* Goal: restore Foundry trace queries and make the same configuration reproducible through Bicep.
* Audience: repository owner operating the synthetic demonstrator.
* In scope: current Azure subscription, Foundry monitoring connection, Application Insights and its linked workspace, infra Bicep and directly related tests/documentation.
* Out of scope: real resident data, unrelated deployment, model calls, presentation edits, remote Git writes without approval.
* Criteria: identify the actual query principal and missing permission; verify a least-privilege live repair; compile and test the matching Bicep configuration.
* Requested output: working live repair and durable infrastructure correction, not only advice.

| ID | Question | Source | Status |
| --- | --- | --- | --- |
| Q1 | Which identity and monitoring resources serve the failing Foundry connection? | User report | Answered |
| Q2 | What permission is missing, and at which scope? | User report | Answered |
| Q3 | What declarative configuration and validation reproduce the repair? | User request | Answered |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence |
| --- | --- | --- | --- | --- |
| D1 | Automatic end-to-end progression | Confirmed | User | Workflow selection 2026-11-30 |
| D2 | Fresh main-based topic branch | Confirmed | Agent | Clean main, no matching open Foundry/trace PR |
| D3 | Full validation tier | Confirmed | Constraint | Infrastructure authorization change |
| D4 | Public query-only monitoring exception | Confirmed | User | User selected query-only on 2026-11-30; live same-query success; private ingestion retained |

## Risks and Open Questions

Public query access widens network reachability, though RBAC remains required. Obtain confirmation before applying it. The workspace currently contains zero AppTraces, so a successful query is not proof of new trace ingestion. Bicep's published connection schema omits ProjectManagedIdentity even though the provider accepts it and current Foundry documentation requires it; use one narrowly documented type-validation suppression, not an API-key workaround.

## Planning Readiness and Next Step

| Field | Record |
| --- | --- |
| Research disposition | executed, complete |
| Decision participation | agent-owned, automatic end-to-end |
| Planning Readiness | Ready; C1-C2, W1-W3 answer Q1-Q3 |
| Research depth and helpers | Focused; Wider, Deeper and Contrarian complete; no helpers |
| Blockers | None established |
| Output mode and planning support | convergence; supports planning once evidence is adequate |
| Continuation owner | Automatic RPI parent |
| Required gates | No live writes during Research; full gate and explicit push approval before publication |
| Next action | Plan query-only exception and scoped publisher/connection; ask before live network write |
| Primary evidence file | .copilot-tracking/research/2026-11-30/foundry-trace-access-research.md |

## Research Record

### Method and Boundaries

* Posture: focused, selected from bounded authorization failure and named Azure/Bicep outputs.
* Evidence root: .copilot-tracking/research/; date from user-supplied 2026-11-30.
* Initial candidate areas: infra/modules/foundry.bicep, monitoring, role assignments, infra README/tests, current Azure account and official Microsoft documentation.
* Prior knowledge: required case-study and knowledge-base entry files read; no matching recent cloud history found.
* Limits: no unrelated changes; never output connection credentials or tokens.

### Extensions and Participation

* Repository guidance selected for branch workflow, infrastructure checks, source boundaries and evidence retention.
* Copilot tracking instructions selected for research and state locations.
* Security planning skills skipped: this is a bounded operational authorization diagnosis, not a threat-model assessment.
* User selected end-to-end; no further intake uncertainty requires a question.

### Research Cycle Log

### Cycle 1

* Wider: inventoried Foundry account/project, connected Application Insights, workspace, source module and current Microsoft guidance. Reflection: querying and ingestion are distinct authorization paths.
* Deeper: read exact connection auth/target, project identity, role definitions, local-auth and public-query settings; reproduced the user error with the Owner CLI identity. Reflection: absence of publisher is real, but user query failure is not missing Owner access.
* Contrarian: tested linked-workspace query under the same caller and inspected inherited roles. It succeeds with zero traces, rejecting the simple "give project identity reader" explanation. Both old and latest published Bicep schemas omit the documented auth type. Reflection: isolate the network exception, preserve ingestion restrictions and disclose type-schema mismatch.
* Synthesis: accept resource-level network explanation and missing publisher; reject unnecessary reader grants and blanket public access. No further cycle is needed before a bounded query-policy trial. Re-enter if the same query still fails.

### Evidence Log

| ID | Claim or finding | Source or location | Retrieved and version |
| --- | --- | --- | --- |
| C1 | No connection or project telemetry role exists | infra/modules/foundry.bicep `project`, `openAiUser`, `diagnostics`; infra/role-assignments.json `assignments` | Source read 2026-11-30 |
| C2 | Monitoring public access shares general flag | infra/modules/monitoring.bicep `workspace`, `appInsights`; infra/main.bicep `monitoring`, `foundry`, `guard` | Source read 2026-11-30 |
| W1 | Deployed connection, RBAC and network settings plus query results | Azure ARM/CLI reads in subscription e51ebc89-79d0-4a52-a82b-01a292eefd5b, group ama | 2026-11-30 |
| W2 | ProjectManagedIdentity and publisher requirements | [Foundry trace ingestion](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-ingestion-entra-authentication) | 2026-11-30; updated 2026-11-26 |
| W3 | Network access and AMPLS controls are distinct from RBAC | [Azure Monitor Private Link](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/private-link-security) | 2026-11-30 |
| W4 | Connection schemas omit documented auth type | [2025-06-01 connection schema](https://learn.microsoft.com/en-us/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/projects/connections) | 2026-11-30 |

No helper was used. No tokens or connection-string values were retained.

### Artifact Self-Check

Reader-facing findings, alternatives, criteria, decisions, evidence IDs, wave reflections and readiness are present. Questions are answered with observed or source evidence; remaining ingestion and publication limits are explicit. Research made no live or source changes.
