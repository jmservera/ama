---
description: Implementation plan for demo Foundry access and authenticated agent tracing
ms.date: 2026-11-30
---

# RPI Plan: Agent trace ingestion and demo Foundry access

## Task Metadata

* Task ID: `agent-trace-ingestion`.
* Date: `2026-11-30`.
* Parent: `foundry-trace-access`.
* Numbering continues from the parent: `P04`, `FR-004`, `NFR-004`, `D10`.

## Executive Summary

Make Foundry reachable for the owner's demo through a separate default-off Bicep parameter, without opening unrelated backing services. Repair authenticated export from application-managed agents using the existing OTLP pipeline and an immutable supported collector image. Verify real agent spans in Application Insights and the Foundry view before the approved push and PR.

Planning is complete. The owner-approved D10 collector updates are deployed and verified. Actual correlated agent spans are stored; the signed-in Foundry detail view remains an acceptance check.

Main integration is complete at merge `9f637d7bd`. Under D16, corrected collectors are ready at API revision 255 and worker revision 12, preserving primary containers. Five external registrations are visible. The new exact operation appears in both project and agent Traces; its detail shows matching metadata and two timeout attempts. All 119 affected source checks passed. Publication remains; no runtime migration occurred.

### What You May Not Know

The project publisher role does not cover API or worker identities. The separate queue worker is deliberately in standby and must not be activated to manufacture agent traffic.

## Phase Checklist

### After

```mermaid
flowchart LR
    accTitle: Authenticated demo agent tracing
    accDescr: The browser reaches Foundry while API spans pass through a managed-identity collector into connected Application Insights.
    subgraph demo["Demo"]
        browser["Browser"]
        app["API and Employee assistant spans; P07"]
        collector["Collector authenticates export; P05"]
    end
    subgraph azure["Azure services"]
        foundry["Foundry is demo-public and Entra-only; P04"]
        insights["Application Insights accepts scoped runtime identities; P05"]
    end
    browser -->|opens| foundry
    app -->|exports loopback OTLP| collector
    collector -->|sends authenticated spans| insights
    foundry -->|queries stored spans| insights
    classDef changed stroke-width:3px
    class app,collector,foundry,insights changed
```

Application instrumentation remains unchanged. P04 alters Foundry reachability only. P05 makes the collector route and publisher scopes explicit. P06 adds sink-side project attribution, maps bounded workflow spans to external-agent conventions, registers metadata and proves the result.

<!-- rpi:phase id=P04 -->
### [x] P04: Make demo Foundry access explicit

Goals:
* The owner's demo can reach Foundry without weakening authentication or exposing unrelated services.

Dependencies:
* None.

Changes in the map: Foundry reachability.

<!-- rpi:task id=P04-T01 -->
#### [x] P04-T01: Add and apply the scoped public Foundry setting

Goals:
* A default-off Bicep setting controls Foundry-only access; the existing demo account is reachable under Entra.

Requirements:
* `FR-004`, `NFR-004`, `NFR-005`.

Details:
* Reuse [infra/modules/foundry.bicep](../../../infra/modules/foundry.bicep)'s public-access expressions. Forward a separate main parameter only into Foundry and add the existing-style development-profile guard.
* Opt in in the development parameter example; keep production/test/pilot defaults private.
* Change only the approved live Foundry account's public network access and ACL default action. Read current flags first; preserve local-auth disablement, project identity, model deployments and private endpoint.
* Run compiled private/default/public/profile policy tests and the existing guard, inventory and reproducibility suites. Update only directly related operator/network/knowledge-base documentation.

References:
* [infra/main.bicep](../../../infra/main.bicep), [infra/modules/guard.bicep](../../../infra/modules/guard.bicep), [infra/tests/test_bicep_policy.py](../../../infra/tests/test_bicep_policy.py).
* Research D9 and C5. The demo exception is owner-approved; it does not accept [docs/adrs/0002-pilot-readiness-architecture.md](../../../docs/adrs/0002-pilot-readiness-architecture.md) for pilot use.

Dependencies:
* None.

<!-- rpi:phase id=P05 -->
### [x] P05: Authenticate application telemetry export

Goals:
* Real application spans reach the connected resource through workload identity rather than rejected local-key authentication.

Dependencies:
* None; source work is independent of P04.

Changes in the map: Collector authenticator and runtime publisher access.

<!-- rpi:task id=P05-T01 -->
#### [x] P05-T01: Declare opt-in collectors and scoped publisher grants

Goals:
* Bicep reproduces the existing OTLP route with a supported authenticator, rather than leaving tracing configured only through manual live edits.

Requirements:
* `FR-005`, `NFR-004`, `NFR-005`, `NFR-006`.

Details:
* Use collector `0.166.0` pinned to the verified Linux/amd64 digest `sha256:3a457b435f530121ad979771bc23d11f7ddd2cc7be219d27db0e6c3751750118`.
* Configure loopback OTLP HTTP, Azure Monitor export with `azureauth`, explicit user-assigned managed identity and `https://monitor.azure.com/.default` scope. No content capture, SDK auto-instrumentation or offline telemetry files.
* Opt-in initializes API export and provisions the collector; the worker remains standby unless its existing operational gates are separately satisfied.
* Scope publisher roles only to the connected Application Insights component and actual enabled runtime identities. Preserve deterministic names, project publisher assignment and connection singleton.
* Test compiled configuration/identity isolation, default-off behavior and conditional grants in existing infra test files. Run a direct fixable HIGH/CRITICAL Trivy scan of this additional immutable collector image; the full runner's four application-image scans do not cover it.

References:
* [infra/modules/containerapps.bicep](../../../infra/modules/containerapps.bicep), [infra/modules/foundry.bicep](../../../infra/modules/foundry.bicep), [infra/role-assignments.json](../../../infra/role-assignments.json).
* [src/core/src/zava_forward/core/telemetry.py](../../../src/core/src/zava_forward/core/telemetry.py), research W5-W11.
* [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md), `FR-036`: task enablement and authority remain unchanged.

Dependencies:
* None.

<!-- rpi:task id=P05-T02 -->
#### [x] P05-T02: Apply the approved tracing-only live update

Goals:
* The running API/worker collectors use their actual identity to export to the intended resource.

Requirements:
* `FR-005`, `NFR-004`, `NFR-005`, `NFR-006`; D10 confirmation.

Details:
* Read latest/ready revisions and resource-group activity before changing shared apps. Preserve application image, unrelated settings, identities, probes and secrets. Do not deploy the entire template over manual live settings.
* Capture only rollback-relevant non-secret configuration; never store full app configuration or connection strings in evidence.
* Create/read back exact scoped publisher roles and update only collector image/configuration/identity selection. If revisions drift before update, re-read and reconcile rather than overwriting.
* Check healthy collectors and bounded diagnostics. Use private ingestion first; any necessary temporary monitoring access window retains Entra and restores exact prior settings.

References:
* Research W6, W10, W11 and D8.
* [infra/README.md](../../../infra/README.md): shared demo, identity and deployment boundaries.

Dependencies:
* `P05-T01`; direct collector scan and explicit D10 approval.

<!-- rpi:phase id=P07 -->
### [ ] P07: Trace the Employee assistant turn

Goals:
* General chat and routed skills have a truthful Employee assistant workflow trace, including zero-model-call rules replies.

Dependencies:
* `P04`, `P05`; approved D17.

Changes in the map: The application adds a content-free Employee assistant workflow boundary before the existing collector.

<!-- rpi:task id=P07-T01 -->
#### [ ] P07-T01: Instrument and register the Employee assistant

Goals:
* The Employee assistant runtime appears in Foundry without promoting rules replies to model calls.

Requirements:
* `FR-008`, `NFR-004`, `NFR-006`; D17 confirmation.

Details:
* Merge current main before its authorized API rollout, retaining the metering correction already deployed by another session.
* Use the existing OTel operation and SDK test helpers around stored and unapproved-storage rules-only chat turns. Give the actual Employee assistant runtime one stable bounded name/ID; General is a selectable/routed skill, not a newly hosted runtime.
* Within the Employee assistant turn, trace the validated selected/routed specialist with its existing capability identity. The owner's Quality screenshot reports one model call and 789 tokens despite a rules-based final answer after source-check withholding; preserve attempted generation and final rules output as separate facts.
* Preserve source filtering, role checks, resident consent, storage approval, model admission, spend controls and existing outcome/meter reporting. Never capture messages or fabricate chat/model spans for zero-call replies.
* Add its metadata-only external registration to the idempotent deployment initialization and test that existing five-capability registration still works.
* Run focused real-SDK chat/privacy/parent-context tests, relevant chat tests and CI-style lint/types. Update the operator documentation and retained evidence.
* Under D17, update only the API image and necessary metadata after fresh shared-app checks. Preserve collector configuration, all other settings and standby worker; verify one bounded synthetic rules-only turn in actual Foundry detail.

References:
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py), [src/core/src/zava_forward/core/telemetry.py](../../../src/core/src/zava_forward/core/telemetry.py), [src/core/tests/test_telemetry.py](../../../src/core/tests/test_telemetry.py).
* [infra/scripts/foundry_agents.py](../../../infra/scripts/foundry_agents.py), [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md) `FR-036`: authority remains unchanged.

Dependencies:
* `P04-T01`, `P05-T02`; D17; current-main integration.

<!-- rpi:phase id=P06 -->
### [ ] P06: Prove traces and publish the reviewed candidate

Goals:
* Actual agent spans are visible, and the combined branch meets publication gates.

Dependencies:
* `P04`, `P05`.

Changes in the map: No new component; proves the full path.

<!-- rpi:task id=P06-T01 -->
#### [ ] P06-T01: Verify a real agent trace and complete publication evidence

Goals:
* A bounded authorized synthetic agent run yields correlated stored spans and a Foundry trace detail view.

Requirements:
* `FR-006`, `FR-007`, `NFR-004`, `NFR-006`.

Details:
* Use an existing registered demo assistant through its authorized path, with one bounded invocation and no new queue/model authority. Do not substitute fabricated spans for an actual agent execution.
* Query requests/dependencies for the actual correlation ID; report log-table counts separately. Inspect Foundry after user browser sign-in, allowing bounded ingestion delay. Do not claim portal acceptance from CLI queries alone.
* The completed hosting research W17/W19 proves a project-attribution gap: the actual operation has 18 stored spans, zero project-tagged, four GenAI and two agent-named. Correct attribution must be reproducible in the existing collector path without content capture or application/worker authority changes.
* D16 is approved for a new tracing-only live rollout, external registrations of the five actual released API assistants and one bounded synthetic verification. Preserve primary containers, current controls and fresh shared-app concurrency checks; do not create hosted/prompt runtimes.
* The deployment CLI conditionally initializes external registrations after successful ARM deployment. Matching records are reused; non-external or mismatched records fail without overwrite. Direct ARM users run the same registration helper explicitly. Registration failure does not roll back infrastructure and must fail initialization.
* Preserve [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md) `FR-036`, `CON-009/AC-057`; trace proof does not satisfy all full-workflow requirements or human review.
* Commit implementation and original evidence, run the full gate on a clean exact-head worktree with the restored pinned tools and fresh external output, then fetch main and verify its receipt. Obtain independent exact-head review before the approved push; create the origin PR and observe applicable hosted checks. No merge is authorized.
* If current main advances without source overlap, use only the runner's documented receipt-validation protocol; never silently rebase or force-push.

References:
* [src/README.md](../../../src/README.md) local RPI gate and hosted coverage.
* Original parent Review and this research; user push/PR authorization.
* [.copilot-tracking/research/2026-11-30/agent-hosting-options-research.md](../../research/2026-11-30/agent-hosting-options-research.md), C7-C9 and W12-W20: current project filter, stable external-agent matching and hosting boundaries.

Dependencies:
* `P04-T01`, `P05-T02`, `P07-T01`; browser sign-in and authorized agent execution.

## User Decisions and Requirements

### Confirmed User Direction

* Publish the branch and create an origin PR after the existing publication gates.
* Prove actual agent emission and Foundry visibility, not an empty successful query.
* Enable public Foundry access for the demo with a configurable Bicep setting.
* Temporary access changes are approved if necessary; capture and restore them.
* Keep content and credentials out of telemetry and keep unrelated services private.
* Merge current main before any further Azure deployment, preserving existing work and avoiding history rewrites.

### Planning Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence | Impact |
|---|---|---|---|---|---|
| D10 | Tracing-only update of collectors on the two shared demo apps | Approved | User | Owner approved the exact two-app collector rollout after source validation and a fresh concurrency check | Preserve application images/settings and avoid overlapping concurrent deployments |
| D11 | Default-off, development-profile-only public Foundry flag | Selected | Agent | Explicit demo-only request and existing guard patterns | Preserve private production/pilot defaults |
| D12 | Existing OTLP pipeline with supported managed-identity authenticator | Selected | Agent | Research W10 image/config validation and W6 missing publisher scopes | No new direct SDK enrichment, prompt capture or queue activation |
| D16 | Corrected tracing-only live metadata rollout and real external registrations | Approved | User | Owner selected repair-and-register | Retain ACA images/task controls; no runtime migration, then verify one bounded real synthetic run |
| D17 | Employee assistant turn tracing, metadata registration and guarded API image rollout | Approved | User | Owner selected implement-and-deploy | Include General/rules-only outcomes without content capture, invented model calls or control changes |
| D18 | Wrap the single pre-existing browser-harness E501 docstring | Approved | User | Owner selected true | No browser behavior or test assertion change; unblock the required full gate |
| D19 | Open a draft PR now and stop new local full-gate execution | Approved | User | Owner selected draft now, then requested PR gates only | Keep absent local-only evidence, live chat proof and acceptance explicit; no merge authorization |

## Planning Readiness and Next Step

| Field | Record |
|---|---|
| Planning execution and readiness | P04/P05 implemented. D16 collectors, five registrations and actual project/agent trace detail are verified; full/independent/hosted publication evidence remains |
| Decision participation | Agent-owned automatic session; exceptional live changes remain user-owned |
| Latest critique | Skipped, inherited child default; original critique preserved |
| Relevant research | [.copilot-tracking/research/2026-11-30/agent-trace-ingestion-research.md](../../research/2026-11-30/agent-trace-ingestion-research.md) |
| Next action | Open the owner-approved draft PR with absent evidence explicit; read exact-head hosted checks. Local full-gate execution is stopped by the owner; P07 live proof remains |

## Goals

* A reproducible demo-access and authenticated-trace configuration.
* Actual stored agent spans, with unchanged model, consent and approval authority.

## Scope and Non-Goals

Foundry access, telemetry collector wiring, scoped publisher grants, approved Employee assistant turn instrumentation and directly related tests/documentation. D18 additionally permits one docstring wrap to unblock lint. No new queue activation, resident data, uncontrolled provider calls, auth bypass or unrelated service exposure. The app's separate 24-hour counter aggregation limit is not included in D17.

## Functional Requirements

* `FR-004`: Foundry public access is separately configurable, private by default and restricted to the development/demo profile; approved live account remains public for the demo.
* `FR-005`: Configured application traces use the supported managed-identity collector and correctly scoped runtime publisher grants, reproducible in Bicep.
* `FR-006`: An actual registered synthetic demo assistant invocation has correlated stored spans and a verified Foundry view; missing data/view access remains explicit.
* `FR-007`: Push the branch and create the origin PR after required final exact-head evidence; no merge.
* `FR-008`: The actual Employee assistant runtime, including General/rules-only turns, has a stable external identity and verified Foundry workflow detail; zero-call replies produce no invented model-call span.

## Non-Functional Requirements

* `NFR-004`: Entra-only authentication, bounded content-free telemetry, private unrelated services and unchanged task/consent/release authority. Temporary monitoring openings are restored; owner-approved Foundry demo access is retained.
* `NFR-005`: Default-off scoped settings, deterministic role names and no secrets in source, outputs, rollback evidence or logs.
* `NFR-006`: Existing focused tests, additional collector image scan, full external exact-head receipt, independent review and applicable hosted CI. Original adverse evidence is preserved.

## Risks and Open Questions

| Item | Affected task | Clearing action |
|---|---|---|
| Shared app updates may conflict with another deployment | P05-T02 | D10 approval plus fresh revision/activity inspection; preserve unrelated image/settings |
| Workbench requires interactive sign-in | P06-T01 | Owner signs in through the shared workbench browser; Foundry is already signed in, but no agent detail view is verified |
| Ingestion or view filtering may still reject spans | P06-T01 | Actual correlation query and portal readback; investigate evidence, not assumed success |

## Test Ownership and Boundaries

* Add at most six focused compiled-policy/identity cases across existing infra test files, plus update directly dependent source inventories/fixtures. Remove no tests.
* Core telemetry behavior is reused and its nine existing SDK/privacy tests passed; add no core tests unless implementation changes core behavior.
* Canonical targets include Bicep, role/network inventories, approved Core chat workflow boundaries and operator docs; compiled JSON and receipts remain external.
* Keep private default/production guard regressions and conditional exporter/authenticator semantics distinct.

## Sources

* [.copilot-tracking/research/2026-11-30/agent-trace-ingestion-research.md](../../research/2026-11-30/agent-trace-ingestion-research.md): verified configuration and selected boundaries.
* [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md): in-review, unsigned v0.21.0; `FR-036` task authority and `CON-009/AC-057` real-platform evidence. This repair does not approve that PRD or satisfy all exercise acceptance.
* [docs/adrs/0002-pilot-readiness-architecture.md](../../../docs/adrs/0002-pilot-readiness-architecture.md): proposed pilot architecture, with separately recorded owner exercise decisions. Demo exposure is not pilot acceptance.

## Critique Disposition

Skipped by the automatic parent child-task default. No new critique or Pass is claimed.

## Follow-Up Items

* Owner-requested research after merging main: assess keeping real agents on ACA versus hosting or registering them in Foundry, including monitoring coverage and preservation of task, consent, approval and spend controls. This request does not authorize a runtime migration or unused placeholder agents.

## Artifact Self-Check

User direction, research sources, requirement coverage, task dependencies, test ownership, publication gates and remaining live confirmations are recorded. No independent critique or human approval is invented.

## Handoff

P04/P05 are complete and the standalone capability detail view is verified.
The automatic parent continues P07-T01 using the current
[.copilot-tracking/changes/2026-11-30/agent-trace-ingestion-changes.md](../../changes/2026-11-30/agent-trace-ingestion-changes.md);
Employee assistant live proof and fresh final publication evidence remain.
