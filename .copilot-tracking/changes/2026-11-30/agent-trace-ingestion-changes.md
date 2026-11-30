---
description: Implementation evidence for demo Foundry access and authenticated agent telemetry
ms.date: 2026-11-30
---

# RPI Changes: Agent trace ingestion and demo Foundry access

## Execution Status

* Status: Partial.
* Declared invocation scope: full plan.
* Completed scope markers: `P04`, `P04-T01`, `P05`, `P05-T01`, `P05-T02`.
* All remaining active-plan markers: `P07`, `P07-T01`, `P06`, `P06-T01`.
* Status basis: live Foundry access, authenticated collectors, five external registrations and actual correlated project/agent trace detail are verified. The assistant exhausted its two permitted attempts with timeouts; publication remains.

## Metadata

* Task ID: `agent-trace-ingestion`.
* Related plan: [.copilot-tracking/plans/2026-11-30/agent-trace-ingestion-plan.md](../../plans/2026-11-30/agent-trace-ingestion-plan.md).
* Implementation date: `2026-11-30`.

## Execution Summary

Foundry allows public access under Entra. Main is merged. The first actual assistant operation lacked project attribution and ended with two timeouts. D16 subsequently authorized metadata correction. Source-derived collectors are ready at API revision 255 and worker revision 12, preserving primary containers; five external-agent records are visible. A fresh real invocation now appears in Foundry's agent trace detail with matching project/agent IDs and two timeout attempts. All 119 affected infrastructure/deployment checks passed; publication remains.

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

### Main integration and hosting findings (`P06-T01`, incomplete)

* The session-owned implementation/evidence was committed as `e9cc0cd90`. Regular merge `9f637d7bd` includes main `25b617e12`; the index conflict retained both tracing and employee-led demo entries. No history rewrite or subsequent Azure deployment occurred.
* One post-merge run of Bicep policy, container contract, network posture and monitoring tests passed all 100 cases in 86.822 seconds. This is focused integration evidence, not a full publication receipt.
* [.copilot-tracking/research/2026-11-30/agent-hosting-options-research.md](../../research/2026-11-30/agent-hosting-options-research.md) completed the ACA/Foundry comparison. Microsoft documents metadata-only external registration; the actual project menu exposes it. Keep existing ACA execution, SQL fences and standby controls.
* A successful count-only query of the prior exact operation returned 18 stored spans, zero exact project-attributed, four GenAI and two agent-named spans. The captured project query requires positive project/GenAI/matching-agent counts. Stable external-agent IDs and the documented operation convention are separately needed for agent-scoped registration.
* At advisory closeout, P06 included the measured gap and completed main merge; D16 was still pending. No registration, runtime, evaluation or additional inference had then been created.

### Approved project attribution and external registrations (`P06-T01`, incomplete)

* The owner selected `repair-and-register` for D16. This authorized metadata-only collector correction, five real external registrations and one bounded synthetic check, not hosted execution or new provider authority.
* Collector traces now carry the exact `microsoft.foundry.project.id`. Existing named workflow spans receive a stable capability ID, `invoke_agent` operation and matching span name. Metrics are unchanged; transformation errors propagate. No message content or new SDK instrumentation is enabled.
* [infra/scripts/foundry_agents.py](../../../infra/scripts/foundry_agents.py) performs conditional, idempotent metadata initialization. It verifies name/kind/ID, creates only after a confirmed missing-record response and refuses mismatched existing records. [infra/scripts/deploy.py](../../../infra/scripts/deploy.py) calls it only after a successful enabled deployment; initialization errors fail explicitly while infrastructure remains deployed.
* Offline validation with the pinned real collector passed. The first combined 95-test run failed one old deployment fixture in six subcases; the corrected deployment suite passed 26 tests. Two long helper strings failed E501, then were corrected without changing behavior. Final CI-style lint passed; 28 deployment/output cases passed in 15.532 seconds.
* Fresh guarded rollout found API revision 254 and worker revision 11 ready. Scoped publisher grants remained present. Corrected collectors read back exactly at API revision 255 and worker revision 12; both primary containers were unchanged. No network opening or full-template deployment was needed.
* The actual project accepted and returned all five metadata-only external registrations: assessment-preparation, funding-evidence, quality-evidence, stock-prioritisation and works-resident-coordination. Each POST and subsequent GET matched the intended external kind and stable ID.
* Browser request-context inspection encountered an unsupported cookie protocol method. In-page fetch remains the ordinary authenticated path; its first inspection had an `ok` property/method mismatch. These tooling failures do not establish an expired session or missing registry permissions. No new synthetic invocation has yet occurred.

### Real post-fix trace and detail view (`P06-T01`, publication incomplete)

* Fresh authenticated registry read confirmed the five releases in force, no global disablement, two maximum calls per request and depth one. Existing proposals on the original case were not reset or retried.
* One D16-authorized `stock-prioritisation` invocation used the existing synthetic case `ZF-2025-0147`: HTTP 202, task `9fce8a453972cd390f24b47fbb6bcad4de3ea1316ab300d9d6851147fc75db28`, correlation `864edc163e6c4cdd8d847bcf0515e29e`. Its terminal state is failed after two attempts; no further invocation or authority change occurred.
* The first metadata query failed because its projection used a reserved Kusto alias. The corrected bounded query succeeded. A subsequent count query found 18 stored spans, all 18 project-attributed, two matching agent IDs and two model-call spans.
* The actual Foundry external-agent Traces table lists that exact correlation. Its detail dialog displayed the trajectory, two chat calls and four errors. Selecting a failed workflow span showed `error.type=timeout`, matching agent name/ID, `invoke_agent`, exact project ID and empty events. This verifies actual collector transformation and viewer rendering, not just configuration.
* The actual project Traces page also lists the exact correlation and `stock-prioritisation`. Its zero-token/$0.00 display is not reconciled billing evidence, just as the agent view's No price is not actual cost.
* The portal builds a completed aggregate root and displayed zero tokens/No price. These are not evidence of a successful proposal, zero provider consumption or measured cost. Stored-count and viewer-count observations remain separate.
* The final affected Bicep/deployment/container/network/monitoring suite passed all 119 cases in 110.902 seconds. Main remained `25b617e12` on fresh fetch. The original critique/Review and all prior failed outcomes are preserved.
* Candidate `41dd2aa99` committed source and original evidence. The first final-gate preflight stopped before checks because the runner's default `/var/run/docker.sock` was inaccessible. Native Docker already uses the local rootless socket `unix:///run/user/1000/docker.sock`; select it explicitly with `DOCKER_HOST` for both execution and receipt verification, as the gate guide requires. No daemon permissions or context were changed.
* Final candidate `dff7db1b589431924c873435f554aa9bc79a6382` received an independent read-only implementation approval with no significant findings. Publication remained pending. The full rootless gate subsequently failed after 2233.5 seconds: browser lint rejected an unchanged 102-character docstring; infra discovery reported 20 failures and one error, principally source-text fixtures that do not follow the newly extracted API/worker container variables and two added guard parameters. Dependent SQL, migration, image and logo groups were blocked, not passed. The failed full receipt remains external at `/home/jmservera/fg-c48a-2/receipt.json`; it cannot authorize publication.
* A later readback found ready API revision 256 on image `ca27f6059`, with the corrected collector retained. In 30 minutes, 2748 stored spans were all project-tagged. This separate shared-app deployment was not performed by this session.
* The app's AI observability endpoint returned HTTP 200 with `status=blocked`, missing metrics and 19818 persisted audit events. Its 24-hour reconstruction uses a 10000-event checkpoint; this is a separate application-counter limit, not failed trace export.
* The owner's screenshot explicitly labels the General reply rules-only with zero model calls. Current OTel agent-name eligibility contains the five standalone assistant capabilities, and the Employee assistant chat path does not create their named workflow wrapper. General chat coverage is a distinct instrumentation gap; zero-call rules output must not be relabelled a model invocation. Any runtime/image and additional live registration extension needs a new owner decision.
* D17 was subsequently approved: the owner selected `implement-and-deploy` for Employee assistant turn tracing, additional metadata registration and a guarded API image rollout after current-main integration, with one bounded synthetic rules-only verification. Conversation content, invented model calls, standby activation and authority changes remain excluded. The separate app-counter aggregation limit is not included in that approval.
* The owner's subsequent Quality screenshot reports one model call and 789 tokens, followed by a rules answer because generated wording failed source checks. This confirms the missing chat workflow boundary affects selected/routed specialists too. P07 now explicitly includes the Employee assistant root plus the validated specialist identity; it must not hide an attempted model call merely because the final text comes from rules.
* D18 was approved for only wrapping the single pre-existing browser-harness docstring. Coupled container fixtures and guard-parameter assertions remain required corrections; no assertions are waived.
* P07 implementation now wraps stored and unstored Employee assistant turns in a fixed `employee-assistant` workflow and keeps validated selected/routed specialist work in a nested existing capability workflow. Parent HTTP context and real attempted model ancestry are preserved; rules-only replies create no model span and content remains excluded. The helper now includes the additional truthful metadata record.
* Existing CI-compatible validation passed: 177 Core chat/SDK/isolation/privacy/routing/meter/scenario/needs tests, bare Core mypy across 436 files, 79 deployment/container/quota fixtures, and Ruff/100-column formatting across all nine modified Python files. An earlier selector named a nonexistent test module; the corrected existing suite passed. Python 3.14 mypy reported an unrelated existing unused ignore; the CI-compatible 3.12 environment passed without changing that file.
* The coupled infra fixtures now follow the extracted primary-container variables, stop at actual declaration boundaries, and preserve image/probe/identity/CPU/module checks. The immutable collector image is the sole deliberate literal exception; guard count is 36.
* D18 wraps only the case-journey docstring. The manifest's actual public recipe is `workbench_browser_check.py`, which was unchanged; its current SHA-256 still exactly matches `8dc866dd4ce8009a666fe4df3068929ab8e6424bc0674a810ecc475c2c7f87c5`. Scenario/needs integrity checks passed; substituting the case-journey digest would have broken that binding.
* Current-main merge `05bb597e3` retained the deployed chat meter fix. Main advanced again during validation; another normal merge is required before the authorized API image rollout. P07 live evidence and a fresh full publication gate remain incomplete.
* Normal merge `2fef59eec` includes main `8cab7b96b`; its additional changes were documentation/presentation evidence, not chat runtime changes. The API image was built from that exact source. The first cached build scan found fixable OS issues; rebuilding without cache ran the existing OS upgrade and the fresh scan passed with no fixable HIGH/CRITICAL findings. No package pins or scanner exceptions were changed.
* The five existing external records were reused and `employee-assistant` was created/read back under D17. No image push or API rollout occurred: two registry-window PATCH attempts failed, and readback verified public access remained Disabled/default Deny with the prior policy unchanged.
* D19: the owner requested a PR in the meantime and selected a draft now with continued validation. The owner then explicitly stopped further local full-gate execution and asked to rely on PR gates. No new full gate was started. The draft must state that hosted checks, current-head independent assessment, live chat proof and local-only/full-tier evidence are incomplete; this direction does not establish merge approval or acceptance.
* Pushed `fix/foundry-trace-access` and created draft [PR #2626](https://github.com/jmservera/ama/pull/2626) to main at `fade8d735715bae37162dab2cbbe3289c1a330e2`. The CLI's GraphQL quota was exhausted; the supported REST endpoint created and verified the draft without changing identity or permissions. Exact-head Source projects CI, infrastructure image build and rubric scoring are running; the legacy reference guard passed. Current Core/API/browser/mssql results are not yet final.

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
| Post-merge affected infrastructure checks | P06 integration | Passed | 100 Bicep/collector/network/monitoring tests; 86.822 seconds |
| Exact operation eligibility counts | P06 attribution diagnosis | Passed | 18 stored, 0 project-tagged, 4 GenAI, 2 agent-named; fails observed project-view condition |
| Corrected collector config | P06 metadata | Passed | Real pinned collector offline validation; trace-only processors and propagated errors |
| Registration/deployment/output checks | P06 metadata | Passed | 28 cases; CI-style Ruff passed after two E501 corrections |
| Guarded metadata rollout | P06 metadata | Passed | Ready revisions 255/12; exact collector readback and preserved primary containers |
| External registrations | P06 catalogue | Passed | Five create responses and GET readbacks matched external kind and capability IDs |
| Final affected infrastructure/deployment suite | P06 source | Passed | 119 cases; 110.902 seconds |
| Fresh correlated attribution | P06 live | Passed | 18 stored and project-tagged spans; two agent-ID matches and two model spans |
| Actual Foundry agent detail | P06 viewer | Passed | Exact trace, trajectory and project/agent/timeout metadata displayed |
| Fresh assistant proposal | P06 execution outcome | Failed | Two permitted attempts; actual timeout errors visible, no successful proposal claimed |
| Independent exact-head assessment | P06 publication | Passed | Read-only implementation approval at dff7db1b5, no significant findings; publication gates still pending |
| Full publication gate | P06 publication | Failed | 2233.5 seconds; infra 20 failures/one error and browser E501; dependent groups blocked; failed external receipt retained |
| Final-gate initial preflight | P06 publication | Blocked | Default Docker socket denied; existing local rootless socket discovered, no check execution claimed |
| Prose detector | Updated Markdown evidence | Unavailable | Configured detector root unset; no installed sloptrim detector found |

## Pre-Review Reconciliation

* Plan markers and task-local context: P04/P05 complete; P06 unchecked.
* Completed-work entries and handoff prose: source and live collector evidence recorded.
* Validation, blockers, remaining work, and follow-up items: current.
* Review readiness: not ready; remaining tasks and publication evidence.

## Blockers

* `P06-T01`: full gate failed on coupled infra fixtures and unchanged browser lint. Correct coupled regressions; the unrelated lint correction needs owner direction. Source corrections invalidate the prior exact-head assessment and require new final evidence. No push or PR occurred.

## Remaining Work

* P06-T01: real agent span/Foundry view proof, full gate, independent review and approved push/PR.

## Authority and Boundaries

Public Foundry access is explicitly approved for this demo. Local authentication remains disabled, private endpoints remain, and unrelated services stay private. Temporary monitoring access, if necessary, must be restored. Queue activation and controlled business actions are not authorized by this change.

## Follow-Up Items

* Hosting assessment completed: ACA execution is retained and truthful external registrations are verified under D16. Native Foundry invocation, managed sessions or excluded evaluation features would need separate requirements/hosting validation; no migration is approved.

## Return-to-Caller State

Implementation partial; automatic parent retains continuation. Main, D16 collectors, external registrations and actual trace/detail-view proof are verified. Full/independent/hosted publication evidence remains; both bounded invocations ended with timeouts.
