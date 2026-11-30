<!-- markdownlint-disable-file -->
---
description: Repair Foundry monitoring queries and declare the project telemetry connection
ms.date: 2026-11-30
---
# RPI Plan: Foundry trace access

## Task Metadata

* Task ID and slug: `foundry-trace-access`
* Plan date: 2026-11-30

## Executive Summary

Restore the Application Insights query path without granting redundant reader access. Declare the project telemetry publisher role and singleton connection in Bicep. The owner approved authenticated public queries only; ingestion and other backing services remain private. Planning is complete and the standard critique returned Pass.

### What You May Not Know

The caller already has Owner. The same query succeeds against Log Analytics, where there are currently zero traces. Project managed identity is used for ingestion, and its publisher role is missing. Restoring query access does not prove future trace ingestion through private endpoints.

## Phase Checklist

### Before

```mermaid
flowchart LR
  subgraph live["Azure monitoring"]
    viewer["Foundry viewer"]
    insights["Application Insights query denied; changed P01/P02"]
    project["Project identity; changed P01/P02"]
  end
  viewer -->|queries| insights
  classDef changed stroke-width:3px
  class insights,project changed
```

### After

```mermaid
flowchart LR
  subgraph live["Azure monitoring"]
    viewer["Foundry viewer"]
    insights["Application Insights authenticated public query; changed P01/P02"]
    project["Project identity publishes telemetry; changed P01/P02"]
  end
  subgraph source["infra/modules/foundry.bicep"]
    connection["ProjectManagedIdentity connection; new P02"]
  end
  viewer -->|queries| insights
  project -->|publishes through permitted network| insights
  connection -->|targets| insights
  classDef changed stroke-width:3px
  classDef new stroke-dasharray:6 4,stroke-width:2px
  class insights,project changed
  class connection new
```

<!-- rpi:phase id=P01 -->
### [x] P01: Restore the live query path

Goals:
* The authenticated owner can query connected Application Insights.

Dependencies:
* D4 approval, received.

Changes in the map: Application Insights query policy and project telemetry permissions.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Apply the scoped Azure repair and prove query success

Goals:
* Resolve the observed InsufficientAccessError using the smallest authorized change.

Requirements:
* FR-001, FR-002, NFR-001.
* Only Application Insights public query changes; retain ingestion settings and AMPLS. No redundant reader grants.

Details:
* Apply query enablement to the existing component and create Monitoring Metrics Publisher at that component for the project identity. Re-run the identical aggregate-only query; record actual zero or nonzero result without claiming populated traces.

References:
* [.copilot-tracking/research/2026-11-30/foundry-trace-access-research.md](../../research/2026-11-30/foundry-trace-access-research.md): W1-W3.

Dependencies:
* None beyond D4.

<!-- rpi:phase id=P02 -->
### [x] P02: Make the repair reproducible

Goals:
* Deployment creates the required telemetry connection and publisher role, with safe default networking.

Dependencies:
* P01 confirms the root-cause repair.

Changes in the map: Application Insights query opt-in, project publisher and new connection.

<!-- rpi:task id=P02-T01 -->
#### [x] P02-T01: Update Bicep, security inventories and operator instructions

Goals:
* Fresh deployments need no portal connection or role setup; existing deployments can adopt their connection name.

Requirements:
* FR-002, FR-003, NFR-001, NFR-002.

Details:
* Add a default-false development-only `allowPublicMonitoringQueries` parameter forwarded only to monitoring query settings. Keep general public access and ingestion unchanged. Expose an optional connection-name parameter so an existing AppInsights singleton is not duplicated.
* The development example explicitly opts into public queries; test and pilot examples retain the default.
* Reference the monitoring component from Foundry, create deterministic project publisher assignment, and create AppInsights/ProjectManagedIdentity metadata from the deployed component. Order the connection after the role assignment.
* Update the role matrix/parser for a project-owned identity instead of attributing its grant to API/agent-runner identities. Extend the existing no-shared-credential check only for the required metadata property, not arbitrary strings.
* Update the network exception inventory, canonical network document and infra README; record the result in the knowledge-base index/log.
* Business source: owner-requested operational repair; ADR 0001 monitoring/Foundry architecture is background, not approval for this new network exception.

References:
* [infra/modules/foundry.bicep](../../../infra/modules/foundry.bicep).
* [infra/modules/monitoring.bicep](../../../infra/modules/monitoring.bicep).
* [infra/main.bicep](../../../infra/main.bicep).
* [infra/role-assignments.json](../../../infra/role-assignments.json).
* [docs/architecture/network-posture.md](../../../docs/architecture/network-posture.md).

Dependencies:
* P01-T01.

<!-- rpi:phase id=P03 -->
### [ ] P03: Validate and review the candidate

Goals:
* Demonstrate that the repair preserves private defaults and is ready for owner-controlled publication.

Dependencies:
* P02.

Changes in the map: tests and documentation verify the changed policy and connection.

<!-- rpi:task id=P03-T01 -->
#### [ ] P03-T01: Run targeted checks, review and the full integration gate

Goals:
* Compile the actual templates and prove explicit query opt-in cannot enable public ingestion or bypass production guards.

Requirements:
* FR-001-FR-003, NFR-001-NFR-003.

Details:
* Test ownership: existing `test_identity_rbac.py` for publisher/identity/scopes; existing `test_bicep_policy.py` for compiled connection, query defaults and development/production guard behavior; existing monitoring-output test for main-to-module forwarding. Maximum four focused new test methods; no removed tests. Update dependent assertions only where the new parameter changes their evaluated inputs.
* Canonical targets are Bicep and JSON; compiled JSON is generated into external/session scratch only. No committed generated templates.
* Run the affected policy, identity, monitoring-output, architecture, network, reproducibility and edge tests with the CI Python path; run ruff on touched Python tests and Bicep build/lint. Review documentation links and diff.
* Perform the one post-implementation Review. Commit implementation plus original dated evidence, then run full `tools/rpi-checks.py --all` into a new short external directory. Any missing prerequisites block publication; no skip or partial receipt counts.
* Resolve GitHub account and configure privacy-safe local email before commit. Ask before pushing, then require exact-head review and applicable hosted checks before publication/merge.

References:
* [infra/tests/test_identity_rbac.py](../../../infra/tests/test_identity_rbac.py).
* [infra/tests/test_bicep_policy.py](../../../infra/tests/test_bicep_policy.py).
* [src/README.md](../../../src/README.md): local RPI gate.

Dependencies:
* P02-T01.

## User Decisions and Requirements

### Confirmed User Direction

* Repair the deployed Foundry/Application Insights setup with Azure CLI.
* Update Bicep so deployment creates the required configuration.
* Automatic end-to-end progression; no automatic Git push.
* Owner approved `query-only` on 2026-11-30: authenticated public queries, private ingestion and private other backing services.

### Planning Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence | Impact |
| --- | --- | --- | --- | --- | --- |
| D4 | Enable public authenticated monitoring queries only | Confirmed | User | User selected query-only | P01/P02 authorized; no ingestion relaxation |

## Planning Readiness and Next Step

Planning is Complete and Ready; standard critique is Complete/Pass with no findings. P01/P02 implementation and 119 focused tests are complete. Review is Complete with publication Not accepted. P03-T01 is blocked by full-gate prerequisites, independent exact-head/hosted evidence and missing push authorization.

## Scope and Non-Goals

Change only Foundry monitoring configuration, the query-specific demo exception and directly related tests/documentation. Preserve private ingestion, local-auth-disabled settings, other backing-service networking, user prose, and publication gates.

## Functional Requirements

* FR-001: the original Application Insights aggregate query succeeds under the authenticated owner.
* FR-002: Foundry project identity receives Monitoring Metrics Publisher at Application Insights only.
* FR-003: Bicep creates the singleton AppInsights/ProjectManagedIdentity connection and permits explicit development-only monitoring queries.

## Non-Functional Requirements

* NFR-001: private ingestion, Entra-only authentication, AMPLS and all unrelated backing-service settings remain unchanged.
* NFR-002: safe defaults and deterministic role naming; no credentials in outputs or committed evidence.
* NFR-003: focused tests plus original Review and full external receipt before remote publication.

## Risks and Open Questions

* P01-T01: zero existing traces means query success does not prove ingestion. Preserve this limit instead of opening ingestion.
* P02-T01: existing singleton connection requires its current name on redeploy; document the discovery command and parameter.
* P02-T01: published Bicep types omit ProjectManagedIdentity; a narrowly justified BCP036 suppression may be required.
* P03-T01: full gate prerequisites may be absent; return the actual blocker and do not publish.
* P03-T01 observed blocker: clean-worktree full gate stops at missing `actionlint`; Python 3.12, Trivy and ShellCheck are also not on PATH. Shared-checkout ignored caches remain untouched.

## Sources

* [.copilot-tracking/research/2026-11-30/foundry-trace-access-research.md](../../research/2026-11-30/foundry-trace-access-research.md): C1-C2 and W1-W4.
* [infra/modules/foundry.bicep](../../../infra/modules/foundry.bicep).
* [infra/modules/monitoring.bicep](../../../infra/modules/monitoring.bicep).
* [infra/main.bicep](../../../infra/main.bicep).

## Critique Disposition

Standard, first-task default; Complete/Pass, no findings. Output: [.copilot-tracking/reviews/plans/2026-11-30/foundry-trace-access-plan-critique.md](../../reviews/plans/2026-11-30/foundry-trace-access-plan-critique.md).

## Artifact Self-Check

Direction, evidence, scope, task requirements/dependencies, safety decision, test ownership and addition/removal limits are recorded. Executive summary matches the current plan. Critique is complete.

## Follow-Up Items

* None.

## Handoff

After standard critique completes with required findings resolved, automatic parent activates Implement using this plan and the dated changes-record path.
