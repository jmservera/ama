---
description: Diagnose actual agent telemetry emission and Foundry visibility
ms.date: 2026-11-30
---

# Task Research: Agent trace ingestion

| Field | Value |
|---|---|
| Date | 2026-11-30, current user date |
| Researcher | RPI Agent |
| Output mode | convergence |

## Executive Summary

Trace queries work, but requests, dependencies and log traces are all empty. The deployed API and worker have OTLP collectors configured, yet those collectors use key-only Azure Monitor export against an Entra-only resource. The actual API and worker identities have no Monitoring Metrics Publisher grant on that resource. The separate queue worker is in standby. Live delivery and portal rendering remain unverified.

## What You May Not Know

Query authorization and trace collection are separate. GenAI spans are stored as requests/dependencies, not necessarily log records in the `traces` table. Enabling a project connection does not instrument application-managed agents or give the application identity ingestion permission.

## Findings

### Existing application spans and deployed collectors are separate contracts

Core already creates content-free workflow and model-call spans and the API initializes this pipeline at startup. Deployed API revision 245 and agents revision 10 set OTLP export to a loopback collector. Neither collector appears in the current Bicep workload template, so a template-only redeployment does not reproduce that live setup.

* Questions: Q4.
* Evidence state: Evidence-backed finding.
* Evidence: C3 core telemetry and API startup; C5 container-app template; W6 filtered live container configuration.
* Confidence and limits: Source and live configuration were read; a correlated exported application span is still missing.

### The actual export identities are not configured for Entra ingestion

Both collectors contain only the `azuremonitor.connection_string` export configuration. No authenticator extension or managed-identity selection is configured. The connected resource requires Entra authentication. Its scoped publisher assignments include only the Foundry project identity, not API principal `6ac4c6b9-c516-4e24-81a6-f32663a93aab` or worker principal `820e0c28-88dc-48c6-a79b-120bfd6b507a`.

* Questions: Q5.
* Evidence state: Evidence-backed configuration mismatch.
* Evidence: W5 Microsoft Entra ingestion requirements; W6 current collector and role reads; W7 collector 0.116.0 authentication contract.
* Confidence and limits: No forbidden export response was observed in the bounded collector logs. This is a verified configuration mismatch, not proof that a particular application span was rejected.

The deployed image label is `0.116.1`, which has no matching contrib source tag. Adjacent release `0.116.0` documents an external auth proxy rather than exporter authenticator support. Release `0.166.0` supports `azureauth` as an exporter authenticator. Its exact Linux/amd64 image passed offline configuration validation under a read-only filesystem, no network, no capabilities and a non-root user.

### A standby queue worker must not be activated just to produce traces

The deployed worker runs `serve` but lacks `ZF_AGENT_RESULT_ROUTE=enabled` and operator allowances. Source keeps that route in standby and does not initialize telemetry there. The API's in-process assistants are a distinct path. Turning on queue consumption would change operational authority and is not a tracing-only fix.

* Questions: Q4.
* Evidence state: Evidence-backed finding.
* Evidence: C4 worker entrypoint; W6 safe environment-name and argument reads.
* Confidence and limits: Standby is supported by source and configuration. No actual queue task was dispatched.

### Portal and private service access remain verification limits

A new browser page is shared, but it currently presents Sign in. The project data-plane list request from the VM is denied because public access is disabled. One ordinary API health request succeeded, yet subsequent monitoring queries remained empty; the collector log classification contained no explicit export error.

* Questions: Q5-Q6.
* Evidence state: Unresolved visibility and delivery.
* Evidence: W9 data-plane denial, browser snapshot and metadata-only probes.
* Confidence and limits: Do not infer a healthy export pipeline from healthy containers or an empty query.

## Recommendation and Alternatives

Select the existing OTLP path with the verified `0.166.0` collector authenticator and publisher grants for the actual runtime identities. Add a separate development/demo Foundry-public-access parameter, default false; do not reuse the all-services public-access switch. Keep local authentication disabled and preserve the queue worker's standby boundary. Monitoring ingestion remains private unless a separately approved temporary verification window is necessary.

## Scope and Questions

* Goal: establish why actual agent traces are absent and what evidence will prove visibility.
* Audience: owner and implementation reviewer.
* In scope: agent execution, trace/exporter initialization, telemetry credentials, deployed application configuration, ingestion networking, Foundry trace selection and the owner-requested configurable demo Foundry public-access exception.
* Out of scope: real resident data, unrelated application work, widening public ingestion without approval, or deployment without the required confirmation.
* Criteria: correlate a synthetic agent execution with actual stored spans and the Foundry view; empty successful queries do not satisfy this criterion.
* Numbering continues from the parent research: Q4 onward, C3 onward, W5 onward, D5 onward.

| ID | Question | Source | Status |
|---|---|---|---|
| Q4 | Do executing agents create and export spans? | Owner's missing-agent-traces report | Open |
| Q5 | Can the deployed exporter reach and authenticate to the connected ingestion resource? | Prior private-ingestion boundary | Open |
| Q6 | Which agent span conventions and filters make these traces visible in Foundry? | Owner's visibility requirement | Open |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence |
|---|---|---|---|---|
| D5 | Extend the repair to actual agent emission and visibility | Confirmed | User | User request 2026-11-30 |
| D6 | Push and create the origin PR after publication gates | Confirmed | User | User request 2026-11-30 |
| D7 | Preserve query-only network approval pending diagnosis | Confirmed | Constraint | Parent D4 |
| D8 | Temporary access opening only if needed for repair/verification | Confirmed | User | User permission 2026-11-30; capture and restore previous access settings; no permanent public-ingestion exception |
| D9 | Enable public Foundry access for this demo, configurable in Bicep | Confirmed | User | User request 2026-11-30; Foundry only, Entra retained, other services unchanged |

## Risks and Open Questions

The ingestion host is `uksouth-1.in.applicationinsights.azure.com`. Its monitoring private DNS zone is linked to the same VNet as the demo app environment. Runtime connectivity and view filters still require live verification. Exact ARM readback confirms private ingestion and disabled local authentication. Browser sign-in is required to prove Foundry rendering. The new collector still needs its planned vulnerability scan and live deployment approval. No prompt content or credentials will be placed in research evidence.

## Planning Readiness and Next Step

| Field | Record |
|---|---|
| Research disposition | Executed, complete |
| Decision participation | Agent-owned; inherited automatic end-to-end session |
| Planning Readiness | Ready; source and authenticated collector configuration establish a bounded fix. Actual stored spans and portal rendering remain implementation acceptance checks |
| Research depth and helpers | Wider, Deeper and Contrarian completed; no helpers |
| Blockers | Live collector/app update requires exact-change confirmation; shared Foundry page still requires sign-in |
| Output mode and planning support | Convergence; supports planning after evidence is sufficient |
| Continuation owner | Automatic RPI parent |
| Required gates or confirmations | Full exact-head receipt, independent review and hosted CI; push and demo Foundry access approved. Collector app updates require confirmation; any temporary ingestion opening must be restored |
| Next action | Automatic parent continues to Plan |
| Primary evidence file | .copilot-tracking/research/2026-11-30/agent-trace-ingestion-research.md |

## Research Record

### Method and Boundaries

* Posture: focused, selected for a bounded existing-system failure with supplied query evidence.
* Evidence root: .copilot-tracking/research; date 2026-11-30 from current user context.
* Prior knowledge: parent foundry-trace-access research and Review establish query success, publisher grant and unchanged private ingestion.
* Initial internal areas: src/agents, src/api, src/orchestrator, infra and their telemetry tests and guides.
* Initial external areas: Microsoft Foundry tracing/Entra ingestion and Azure Monitor private-link documentation.
* Limits: no arbitrary cycle ceiling; stop on sufficient evidence or a named blocker.
* Scope extensions: actual agent trace emission and rendering, explicitly requested by the owner.

### Extensions and Participation

| Extension | Disposition | Scoped contract |
|---|---|---|
| Repository instructions | Selected | Branch reuse, privacy, synthetic data, full publication gate and live-change confirmation |
| Telemetry Foundations | Selected | OTel conventions, correlation, bounded metadata and default-deny sensitive content |
| RPI Research | Selected | Read-only three-wave evidence collection |
| Web design skills | Skipped | No UI code changes; browser inspection only |

### Research Cycle Log

Cycle 2 continues the parent's numbering.

* Wider: inspected source entrypoints, core telemetry, workload template, live app configuration and current Foundry documentation.
* Deeper: verified actual collector topology, runtime identities, role scope, worker mode and upstream authentication contracts.
* Contrarian: confirmed that collector containers are ready with zero restarts and bounded logs show no export errors; generated a normal HTTP request and queried all three relevant tables. These observations do not establish successful ingestion. All nine real SDK telemetry/privacy tests passed. Private monitoring DNS is linked to the runtime VNet. Version-pinned collector configuration validation passed without network access.
* Synthesis: existing application instrumentation is reusable; fix authenticated export, publisher scopes and missing declarative collector wiring. Add only the separately requested Foundry demo-public-access switch.
* Re-entry decision: no further research cycle is needed before bounded planning. Live traffic, ingestion readback and browser rendering remain explicit implementation checks, not claimed research outcomes.

### Evidence Log

Parent C1-C2 and W1-W4 remain historical evidence.

| ID | Claim or finding | Source |
|---|---|---|
| C3 | Explicit OTLP pipeline and closed workflow/GenAI spans | src/core/src/zava_forward/core/telemetry.py `initialize`, `operation`; src/api/src/zava_forward/api/server.py `main` |
| C4 | Standby prevents queue consumption and exporter startup | src/agents/src/zava_forward/agents/worker.py `main` |
| C5 | No declarative OTLP collector route | infra/modules/containerapps.bicep `commonEnv`, `api`, `agents` |
| W5 | Publisher permission belongs to each actual ingestion identity | https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-ingestion-entra-authentication; retrieved 2026-11-30 |
| W6 | Loopback OTLP configured; no collector authenticator or runtime publisher grants; replicas ready | Filtered Azure app, role and replica reads in ama, 2026-11-30 |
| W7 | Older collector needs external AAD proxy | https://raw.githubusercontent.com/open-telemetry/opentelemetry-collector-contrib/v0.116.0/exporter/azuremonitorexporter/AUTHENTICATION.md; retrieved 2026-11-30 |
| W8 | Supported outbound managed-identity authenticator added 2025-10-21 | Current upstream AUTHENTICATION.md and azureauthextension/README.md; authentication commit ab7cc37046e8ac5f860a597cd3ee1b4edd2e8779; retrieved 2026-11-30 |
| W9 | Empty stored tables, unsigned browser and private project endpoint | Live project data-plane denial, browser snapshot, safe collector log classification and aggregate queries, 2026-11-30 |
| C6 | All nine real SDK span/privacy tests passed | src/core/tests/test_telemetry.py, PYTHONDONTWRITEBYTECODE=1; 2026-11-30 |
| W10 | Verified collector image and offline managed-identity configuration | otel/opentelemetry-collector-contrib:0.166.0, linux/amd64 digest sha256:3a457b435f530121ad979771bc23d11f7ddd2cc7be219d27db0e6c3751750118; official versioned AUTHENTICATION.md and local docker validate, 2026-11-30 |
| W11 | Private ingestion and local-auth enforcement retained; runtime VNet has monitoring DNS link | Exact Azure ARM flags and private DNS link readback, 2026-11-30 |
