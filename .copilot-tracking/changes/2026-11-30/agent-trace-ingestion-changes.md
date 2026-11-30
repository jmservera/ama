---
description: Implementation evidence for demo Foundry access and authenticated agent telemetry
ms.date: 2026-11-30
---

# RPI Changes: Agent trace ingestion and demo Foundry access

## Execution Status

* Status: Partial.
* Declared invocation scope: full plan.
* Completed scope markers: `P04`, `P04-T01`, `P05`, `P05-T01`, `P05-T02`.
* All remaining active-plan markers: `P06`, `P06-T01`.
* Status basis: live Foundry access, authenticated collectors and actual correlated GenAI spans are verified. The assistant exhausted its two permitted attempts with timeouts; Foundry detail-view evidence and publication remain.

## Metadata

* Task ID: `agent-trace-ingestion`.
* Related plan: [.copilot-tracking/plans/2026-11-30/agent-trace-ingestion-plan.md](../../plans/2026-11-30/agent-trace-ingestion-plan.md).
* Implementation date: `2026-11-30`.

## Execution Summary

Foundry allows public access under Entra. The authenticated collectors and scoped workload publisher roles are deployed; API revision 253 and worker revision 11 are ready with unchanged primary containers. A normal health request produced a matching stored span. The signed-in Foundry Traces page queries without an access error but has no project traces. Actual agent ingestion remains unverified.

## Completed Work

### Demo Foundry access (`P04-T01`)

* Behavior: `aif-cutover-test-rzsrg` has `publicNetworkAccess: Enabled`, ACL default `Allow`, and `disableLocalAuth: true`. Only the two network properties were changed.
* Files: [infra/main.bicep](../../../infra/main.bicep), [infra/main.bicepparam](../../../infra/main.bicepparam), [infra/modules/guard.bicep](../../../infra/modules/guard.bicep), [infra/tests/test_bicep_policy.py](../../../infra/tests/test_bicep_policy.py), [infra/README.md](../../../infra/README.md), [infra/network-posture-inventory.json](../../../infra/network-posture-inventory.json), [docs/architecture/network-posture.md](../../../docs/architecture/network-posture.md), [docs/reference/README.md](../../../docs/reference/README.md), [docs/reference/log.md](../../../docs/reference/log.md).
* Source behavior: default-off Foundry-only switch, development guard, explicit development-example opt-in and NP-EX-009. All other network forwarding remains unchanged.
* Validation: independent live ARM readback and authenticated agent-list request passed; 98 compiled-policy/identity/inventory/reproducibility tests passed; hosted-CI Ruff recipe and isolated format check passed.

### Authenticated collector deployment (`P05-T01`)

* Files: [infra/modules/containerapps.bicep](../../../infra/modules/containerapps.bicep), [infra/modules/foundry.bicep](../../../infra/modules/foundry.bicep), [infra/main.bicep](../../../infra/main.bicep), [infra/main.bicepparam](../../../infra/main.bicepparam), [infra/role-assignments.json](../../../infra/role-assignments.json), [infra/tests/test_bicep_policy.py](../../../infra/tests/test_bicep_policy.py), [infra/tests/test_container_contract.py](../../../infra/tests/test_container_contract.py), [infra/tests/test_network_posture.py](../../../infra/tests/test_network_posture.py), [infra/monitoring-runbooks.md](../../../infra/monitoring-runbooks.md).
* Behavior: default-off `enableAgentTelemetry` adds API/worker loopback collectors, bounded OTLP settings and component-scoped publisher grants only for deployed collectors. The development example opts in. Workload identity is selected per collector; the standby worker and model/task authority are unchanged.
* The collector image is immutable, uses `azureauth`, and retains Entra-only private ingestion. Unrelated job settings remain unchanged.
* Existing fixtures now assemble conditional container arrays without evaluating contained ARM fields. Secret validation inspects both optional branches in their owning nested template, not just the disabled default.
* Validation: Bicep compilation passed; both new collector/identity-isolation tests passed; the 128-test affected run had 127 passes and one remaining fixture error, which was corrected and passed in its exact targeted rerun. Final isolated Ruff lint/format checks passed for all three changed Python test files. Three focused tests were added in total; none removed.
* Earlier implementation checks failed at an extraction boundary and old literal-array fixture assumptions. These were corrected; failed checks are not claimed as passes.

## Implementation-Time Plan Updates

* Local sequencing: applied the explicitly approved live Foundry change first because the owner repeated the immediate-access request. No requirement, scope or architecture changed.
* D10 evidence refreshed: API latest/ready revision 248 and worker revision 10 retain their original application images and old collectors. Recent API write activity means a fresh concurrency check is required before any tracing-only rollout.
* D10 approved: the owner authorized the exact tracing-only collector updates after source validation and a fresh concurrency check. Unrelated application images, settings, secrets and standby controls remain unchanged.
* First live preparation made no changes: a conservative activity check stopped on non-terminal Accepted records. Independent revision readback showed the newest event at 13:22:37 preceded healthy, Provisioned, Running revision 252 created at 13:22:44. Reconcile historical events with that completed revision, while retaining a fresh template/identity/readiness comparison before PATCH.
* The next preparation stopped before writes because Azure CLI rejects combining `--scope` with `--all`. Use explicit component scope and subscription, without principal-name enrichment. The corrected execution succeeded.

### Scoped live collector repair (`P05-T02`)

* API and worker now have Monitoring Metrics Publisher at the connected Application Insights component, selected by their existing workload principal IDs.
* Both collectors use the source-derived immutable `0.166.0` image and managed-identity configuration. Private ingestion and local-auth disablement remain unchanged; no temporary monitoring opening was needed for rollout.
* API latest/ready revision is 253; worker latest/ready revision is 11. Fresh readback matched the intended collector image/configuration and the preserved primary container exactly.
* The worker's standby settings, application images, secrets, identities, probes and unrelated configuration were retained. This proves deployment, not ingestion or actual agent execution.

### Transport verification and authorized execution prerequisite (`P06-T01`, incomplete)

* One ordinary health request returned HTTP 200 and produced a stored `zava-forward-api` request at `2026-11-30T13:31:21.9420346Z`, operation ID `fc22a585dac941539c528b0a608e6733`, with success True. The correlation appeared after ingestion delay.
* A subsequent bounded aggregate query found 130 requests and 658 dependencies in 15 minutes, one matching health correlation and no GenAI spans. Log-trace rows were absent. These counts prove collector transport, not agent execution.
* The shared Foundry browser is now signed in. Its project Traces view loads without the original access error and shows "No project traces yet".
* Azure CLI cannot obtain an API-audience token (`AADSTS65001`, `AADSTS650057`). No consent, application permission or authentication setting was changed. The ordinary workbench sign-in page is open for the owner; it requests interactive sign-in.
* The public workbench labels its data synthetic. After authorized sign-in, inspect existing task enablement and use only one eligible bounded synthetic invocation. Do not activate the standby worker or bypass release, model, spend or consent controls.
* Owner sign-in completed. The authenticated assistant registry reports all five releases in force, no global disablement, two maximum provider calls per request and agent depth one. Disabled conversational and aftercare tasks remain disabled.
* One authorized `stock-prioritisation` invocation for synthetic case `ZF-2025-0148` returned HTTP 202, task `6d8b7cb2a4da0bb42330b59546d41501524972bb9d43a3893830fd6daa69ae41`, with request/queue correlation `e264050648c642649bd65b77a2f6abc9`.
* That exact operation has two stored `invoke_workflow stock-prioritisation` spans and two `chat` spans, with agent/provider metadata and error status. The task finished `failed` after its two allowed attempts, outcome `timeout`. No successful proposal, token usage, paid-call count or cost is claimed.
* The Foundry project view still needs detail-view proof. Its query request has `query` and `params` fields; inspect its actual filtering before changing trace metadata.
* Owner requested merging current main before any further Azure deployment. Commit the session-owned work, merge latest `origin/main` without rebasing or force-pushing, preserve both sides of knowledge-base updates, and rerun affected validation before another rollout.

## Business Alignment

* None.

## Validation Record

| Check | Scope | Status | Evidence or reason |
|---|---|---|---|
| ARM readback | Live Foundry account | Passed | Enabled, Allow, local authentication disabled |
| Authenticated agent-list request | Project data plane | Passed | Request succeeded; empty `data` array, not trace proof |
| Focused compiled policy/guard/inventory tests | P04 source | Passed | 98 tests; 113.041 seconds |
| Hosted-CI Ruff recipe and isolated format check | Modified infra Python | Passed | E,F,I,B,UP py312 line length 100 |
| Default-config Ruff invocation | Policy test | Failed | Three identical violations reproduced on committed HEAD; unrelated, left unchanged |
| Browser rendering | Foundry project Traces | Passed | Signed-in view loaded without an access error; no project traces, so detail-view acceptance remains unavailable |
| Collector image vulnerability scan | Additional collector digest | Passed | Trivy 0.76.0, fixable HIGH/CRITICAL, zero reported vulnerabilities |
| Final affected Bicep/identity/hosting/network checks | P05 source | Passed | 127 unchanged cases passed in the final broad run; corrected remaining case passed targeted; new authentication and role-isolation cases passed |
| Final isolated Ruff lint/format | Three changed infra test files | Passed | Hosted recipe; all checks passed |
| Guarded live collector repair | P05-T02 | Passed | Scoped roles present; revisions 253/11 ready; collector readback matches; primary containers unchanged |
| Correlated HTTP ingestion | P06 transport only | Passed | Exact health operation ID stored with HTTP 200/success; no public monitoring ingestion opening |
| Authorized assistant enablement | P06-T01 prerequisite | Passed | Owner signed in; five releases in force and existing bounded authority retained for the completed invocation |
| Actual correlated GenAI ingestion | P06-T01 partial acceptance | Passed | Exact operation contains two workflow and two model-call spans; terminal task failed after two timeout attempts |
| Successful assistant proposal | P06-T01 invocation outcome | Failed | Existing bounded task exhausted two attempts with timeout; no controls changed or further invocation made |
| Agent ingestion and full publication gate | P06 | Unavailable | Not yet executed; subsequent plan task |
| Prose detector | Updated Markdown evidence | Unavailable | Configured detector root unset; no installed sloptrim detector found |

## Pre-Review Reconciliation

* Plan markers and task-local context: P04/P05 complete; P06 unchecked.
* Completed-work entries and handoff prose: source and live collector evidence recorded.
* Validation, blockers, remaining work, and follow-up items: current.
* Review readiness: not ready; remaining tasks and publication evidence.

## Blockers

* `P06-T01`: actual stored agent spans are verified; Foundry detail-view acceptance remains unverified. Merge current main before any further Azure deployment.

## Remaining Work

* P06-T01: real agent span/Foundry view proof, full gate, independent review and approved push/PR.

## Authority and Boundaries

Public Foundry access is explicitly approved for this demo. Local authentication remains disabled, private endpoints remain, and unrelated services stay private. Temporary monitoring access, if necessary, must be restored. Queue activation and controlled business actions are not authorized by this change.

## Follow-Up Items

* After merging main, assess ACA versus Foundry hosting/registration against current official capabilities and this repository's actual control boundaries. No migration, decorative agent creation or new provider authority is approved.

## Return-to-Caller State

Implementation partial; automatic parent retains continuation. Actual correlated agent/model spans are stored; the bounded invocation ended with timeouts. Merge main before another deployment. Foundry detail-view proof and publication gates remain.
