---
description: Compare ACA and Foundry agent hosting and monitoring without authorizing migration
ms.date: 2026-11-30
---

# Task Research: Agent hosting and Foundry monitoring

| Field | Value |
|---|---|
| Date | 2026-11-30 |
| Researcher | RPI Agent |
| Output mode | convergence, advisory research only |

## Executive Summary

Keep the real Zava Forward assistants on ACA and link them in Foundry as external agents. Moving their execution is unnecessary for the requested agent catalogue and trace views. Microsoft documents this metadata-only integration, and the live project's menu includes `Link external agent`.

The empty project view has a measured attribution gap. The existing synthetic operation has 18 stored spans, including four GenAI spans and two spans with an agent name, but zero spans tagged with the Foundry project ID. The portal's actual query requires all three categories. Correct attribution is needed even when the connected Insights resource already receives telemetry.

Main has been merged into the tracing branch and 100 affected infrastructure tests passed. This assessment made no Azure configuration changes, registrations or model calls. The original repair still needs a post-fix Foundry detail view and publication gates.

## What You May Not Know

Foundry registration does not move or invoke an external agent. The workbench remains its invocation surface.

Managed Foundry hosting is a separate product choice: it gives custom containers dedicated identities/endpoints and managed session compute. It does not replace this application's approval, consent or model-call fences.

## Findings

### External registration is a documented alternative to moving the runtime

Microsoft documents metadata-only external-agent registration: the agent stays on its existing host and endpoint, while Foundry matches ingested spans using `gen_ai.agent.id`. Its example requires an `invoke_agent` span. This could meet the demo goal without moving SQL-owned execution to another hosting platform.

* Questions: Q7, Q8, Q9.
* Evidence state: Evidence-backed finding for the documented contract and live linking menu; registration readback is not yet verified.
* Evidence: W12 external-agent guide; W20 live menu; C7 existing task execution.
* Confidence and limits: Official documentation was retrieved; no registration or new runtime has been created.

### Managed hosting changes more than the trace viewer

Foundry hosted agents run custom containers under dedicated agent identities and endpoints, with managed session/sandbox lifecycle and protocol handlers. The current core owns task claims, fences and completion, while the separate queue worker remains intentionally standby.

* Questions: Q8, Q10.
* Evidence state: Evidence-backed finding.
* Evidence: W13 hosted-agent concepts; C7 `Assistants.execute`; C8 worker `main`.
* Confidence and limits: A hosting adapter and permission/release changes would need separate validation; no migration is implied.

### The live project query requires project attribution

The actual project Traces request groups spans by operation and requires `project_tagged_count > 0`, `gen_ai_count > 0` and `matching_agent_count > 0`. The project count tests `microsoft.foundry.project.id` or the compatibility attribute `gen_ai.azure_ai_project.id` against the exact ARM project ID. Current telemetry supplies GenAI operation and bounded agent names, but not either project attribute. Exporting spans to the project's connected Insights resource alone therefore does not satisfy this viewer's query.

An exact-operation, metadata-only Insights query returned `stored_span_count=18`, `project_tagged_count=0`, `gen_ai_count=4` and `matching_agent_count=2`. This operation therefore fails the observed eligibility condition. It was the prior two-attempt timeout run, not a new inference.

* Questions: Q7, Q9.
* Evidence state: Evidence-backed finding for the current portal, not a promise that its internal query is a permanent API.
* Evidence: C9 `telemetry.operation` and explicit resource construction; W17 captured authenticated project query; W19 exact-operation count query.
* Confidence and limits: The portal still displays zero traces. No historical span has been rewritten and no post-fix detail view is claimed. Agent-specific registration/ID matching is a separate documented requirement in W12.

### External registration does not provide every Foundry feature

External registrations support agent-scoped traces and trace-based evaluation. They do not provide runtime invocation or gateway blocking, and Microsoft currently excludes Foundry human evaluation and AI red teaming for these agents. Conversation evaluation additionally requires conversation/message attributes that the current content-free trace contract does not supply.

The registration guide's automatic instrumentation example enables message-content capture. Do not copy that setting: the existing explicit instrumentation limits attributes and disables exception events. Catalogue and latency/error tracing need identity metadata, not resident prompts or outputs.

* Questions: Q7, Q8, Q10.
* Evidence state: Evidence-backed finding.
* Evidence: W12 current limitations and instrumentation example; C9 explicit resource/span limits and settled usage recording.
* Confidence and limits: No evaluation or content-capture change was enabled. Metadata-only traces cannot establish answer-quality scores.

### Hosted-agent capabilities may justify a later move, but do not remove application controls

Hosted agents add managed sessions, protocol endpoints, dedicated agent identity, persistent session/state-store facilities and platform recovery primitives. Recovery can reenter a handler from its beginning; the application still owns checkpoints and duplicate-side-effect prevention. The existing SQL claims and send fences cannot be dropped.

Hosting is billed per active session's allocated CPU/memory; model and tool use are separate. `uksouth` is listed for hosted agents and matches this account, but quota and deployability were not tested. Cloud red teaming supports hosted containers but its listed regions do not include UK South, and its tool matrix has exclusions. A hosting move would not make every monitoring feature available in the current region.

* Questions: Q8, Q10.
* Evidence state: Evidence-backed finding for documented capabilities; subscription deployment suitability remains unknown.
* Evidence: W13 lifecycle, networking, pricing and regions; W14 recovery responsibilities; W16 red-teaming region/target/tool matrix; C7 task/fence ownership; W18 account region.
* Confidence and limits: No hosted deployment, new identity, quota reservation or cost estimate was created. Preview session-compute APIs and experimental .NET external-agent annotations do not establish an overall service release status.

## Recommendation and Alternatives

Select ACA execution plus truthful external-agent registration for this demo. Use stable, bounded agent IDs tied to the actual released API assistants, the documented `invoke_agent` convention, and exact Foundry project attribution. Keep the authenticated private collector path, source/task fences, consumption limits, manual approvals and worker standby.

| Option | What it provides | Decision and limitation |
|---|---|---|
| ACA with correctly attributed telemetry only | Project trace view and existing Insights diagnostics | Insufficient for a populated Foundry agent catalogue |
| ACA plus external registration and matching metadata | Real catalogue entries, agent/project trace views and eligible trace evaluations | Selected; Foundry does not invoke or host these agents |
| Foundry hosted containers | Managed sessions, dedicated identities/endpoints and native protocol hosting | Defer; changes deployment/state/identity ownership and needs separate validation |
| New gateway-based Control Plane custom agents | Historically proxied agent traffic | Reject for new integration: W12 says new registrations are unavailable and names deprecation on May 7, 2027 |

Reconsider managed hosting if the demo must invoke agents from Foundry rather than the workbench, or if managed session lifecycle or supported cloud red teaming becomes a requirement. Do not create unused prompt agents to imitate the real ACA runtime.

Do not replace the existing collector with ACA's managed Insights destination as a shortcut. W15 says that destination requires local authentication and does not export metrics to Insights; this stack intentionally disables local authentication and already has authenticated trace transport.

## Scope and Questions

* Goal: answer whether Foundry hosting is necessary for the desired monitoring and whether ACA remains appropriate for this application.
* Audience and use: owner preparing the synthetic demo and making an architecture choice.
* In scope: actual application ownership boundaries, current Foundry hosting/registration/monitoring capabilities, telemetry contracts, regional or preview limits and migration consequences.
* Out of scope: runtime migration, new Azure resources, paid inference, additional assistant invocations, new consent or spend authority, private datasets and unrelated cleanup.
* Criteria: distinguish measured current behavior from advertised capabilities; preserve SQL-owned task fencing, source checks, approvals, resident consent and bounded consumption.
* Requested output: source-grounded comparison and advisory recommendation, not an implementation plan.
* Numbering continues from agent-trace-ingestion: questions Q7 onward, code evidence C7 onward, external evidence W12 onward and decisions D13 onward.

| ID | Question | Source | Status |
|---|---|---|---|
| Q7 | Which monitoring capabilities work for real agents remaining on ACA? | Owner request | Answered: attributed project traces, externally registered agent traces and eligible trace evaluation; limits recorded |
| Q8 | What does hosting or registering agents in Foundry add, and what runtime changes does it require? | Owner request | Answered: registration is metadata-only; hosting adds endpoints/identity/session lifecycle |
| Q9 | Why does the project trace view remain empty despite stored correlated GenAI spans? | Actual invocation evidence | Measured attribution gap excludes the existing operation; post-fix UI proof remains in the implementation task |
| Q10 | Which option preserves this repository's operational controls with the least justified change? | Case-study architecture and current application | Answered: ACA plus matching attribution/external registration |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence and impact |
|---|---|---|---|---|
| D13 | Merge main before any further Azure deployment | Confirmed and satisfied | User | Merge 9f637d7bd includes 25b617e12; 100 affected tests passed |
| D14 | Compare ACA and Foundry hosting/registration | Confirmed | User | Research and recommendation only; no migration authority |
| D15 | Keep ACA and link actual external agents | Selected, advisory only | Agent | C7-C9 and W12-W20; catalogue/tracing needs no runtime migration |

## Risks and Open Questions

* Post-fix project/agent detail views remain unverified. The menu exposes external linking, but no registration was submitted or read back.
* Existing workflow spans lack stable agent IDs and use `invoke_workflow`, not the external guide's `invoke_agent` convention. Correct metadata before declaring agent-scoped visibility.
* Recorded spans cannot be retroactively attributed by changing a collector. A fresh legitimate execution is required for new trace proof; do not fabricate or rewrite historical telemetry.
* Trace attribution does not fix the prior model timeout or establish output quality, token usage or cost.
* Native Foundry invocation, human evaluation and red teaming are not supplied by external metadata registration. Hosting suitability needs exact feature/region/network/identity checks if those requirements arise.
* Some browser bootstrap/resource errors occurred. They were not correlated to the analytics resolver's result; no claim is made that attribution is the only possible portal issue.

## Planning Readiness and Next Step

| Field | Record |
|---|---|
| Research disposition | Completed, advisory convergence |
| Decision participation | Agent-owned; inherited automatic session |
| Planning Readiness | Not applicable; advisory assessment only, no migration plan requested |
| Research depth and helpers | Balanced; Wider, Deeper and Contrarian completed; no helpers |
| Blockers | None for assessment; Foundry detail-view proof remains outstanding in the implementation task |
| Output mode and planning support | Convergence for an advisory answer; no planning handoff authorized |
| Continuation owner | RPI parent |
| Required gates or confirmations | No Azure writes or new model calls; prior publication gates remain |
| Next action | Return attribution/registration findings to the original tracing repair; no hosting migration handoff |
| Primary evidence file | .copilot-tracking/research/2026-11-30/agent-hosting-options-research.md; existing session date |

## Research Record

### Method and Boundaries

* Posture: balanced, default; external registration could materially change the choice between bare ACA and managed Foundry hosting.
* Evidence root: `.copilot-tracking/research`; session date `2026-11-30`.
* Initial internal areas: case study/addendum, knowledge-base index, proposed pilot ADR, core assistant dispatch/consumption, API composition, worker standby and infrastructure monitoring guides.
* Initial external areas: official Foundry Agent Service, hosted agents, external-agent control plane, tracing and ACA observability documentation.
* Prior knowledge: earlier tracing research and current changes record; the exact synthetic operation has stored workflow/model spans. Do not infer a successful model output or portal view from those rows.
* Explicit limits: no new Azure writes, inference, private data, migration plan or implementation; no artificial cycle/source ceiling.

### Extensions and Participation

| Candidate | Disposition | Scoped contract |
|---|---|---|
| Repository instructions | Selected | Case-study context, authority, evidence classification, branch safety and durable findings |
| RPI Research | Selected | Research-only write boundary and ordered Wider/Deeper/Contrarian waves |
| Telemetry Foundations | Selected; reactivated at implementation handoff | Bounded metadata, correlation and content-free evidence |
| Architecture Review/ADR authoring | Skipped | No formal architecture record or adoption decision requested |
| Web design skills | Skipped | No web changes or UI-design review; portal contract inspection only |
| Security planning/review | Skipped | No vulnerability audit or threat-model request |

### Direction and Participation

The request and earlier automatic session establish the scope. No intake question is needed. Findings may support a recommendation but cannot authorize deployment or migration.

### Research Cycle Log

### Cycle 3

#### Wider

* Evidence: W12 documents external registration without hosting or gateway invocation; W13 documents custom hosted containers and identity/lifecycle ownership. C7/C8 show the existing SQL-owned task path and standby boundary.
* Reflection: The initial ACA-versus-Foundry binary is incomplete. Prioritize the external registration matching contract, actual portal filtering and hosted-agent limits before selecting a recommendation.

#### Deeper

* Evidence: W12 requires stable `gen_ai.agent.id` on `invoke_agent`, metadata-only `ExternalAgentDefinition` and matching `otel_agent_id`; it supports interaction/conversation trace evaluation but excludes human evaluation and AI red-teaming. W13 provides managed session persistence, per-agent identity, Responses/Invocations protocols, allocated per-session compute billing and private networking.
* Evidence: C9 lacks Foundry project attribution and stable agent IDs; W17 proves the live project query requires exact project attribution in addition to GenAI/agent metadata. W18 ARM readback places the current account in `uksouth`, which W13 lists as supported.
* Reflection: Retain ACA as a viable host, but do not claim registration alone repairs the global project view. Correct project attribution and agent-specific IDs are distinct needs. A managed-hosting move adds lifecycle/persistence and identities, not just a different viewer.

#### Contrarian

* Evidence: W12 explicitly excludes human evaluation/red teaming and does not proxy or invoke an external runtime. Its sample's message capture conflicts with the current metadata-only contract.
* Evidence: W14 says hosted recovery reenters from the beginning and leaves side-effect/checkpoint responsibility to the application. W16 supports hosted containers for cloud red teaming but excludes current UK South and several tool types. W15's managed ACA Insights destination requires local authentication, unlike the selected sidecars.
* Reflection: ACA plus registration meets catalogue/tracing, not every Foundry feature. Hosted containers are a real alternative for native invocation/session lifecycle, but not a corrective shortcut for missing attribution or timeout handling. Preserve application controls regardless of host.

#### Synthesis and re-entry

* Accepted: C7-C9 and W12-W20 for bounded ownership, matching/filtering contracts, current UI capability and documented alternatives.
* Rejected: a forced runtime migration solely for traces; decorative unused agents; a new deprecated gateway integration; message-content capture; a local-authentication workaround.
* Deferred: managed-hosted suitability, quotas and any native-invocation/red-team requirement; runtime timeout investigation and post-fix detail proof belong to their implementation scope.
* Re-entry: not required for this advisory decision. Re-enter when native Foundry invocation or a currently excluded evaluation feature becomes a requirement, or an actual post-fix query contradicts the measured attribution contract.
* Participation: agent-owned; no unresolved research decision needs a walkthrough. Live registration/deployment consent remains a separate implementation decision.

### Evidence Log

| ID | Claim or finding | Source or location | Retrieved/version |
|---|---|---|---|
| C7 | Core owns bounded task claims, send fences and completion | `src/core/src/zava_forward/core/assistants.py` `Assistants.execute`, `_execute_claimed` | Current merged source; not applicable |
| C8 | Separate queue worker is standby until its explicit route flag | `src/agents/src/zava_forward/agents/worker.py` `main` | Current merged source; not applicable |
| C9 | Explicit telemetry has bounded operation/name metadata but no project attribution or stable agent ID | `src/core/src/zava_forward/core/telemetry.py` `initialize`, `operation` | Current merged source; not applicable |
| W12 | External registration matches stable agent IDs without hosting/proxying | [Register external agents](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/register-external-agent) | 2026-11-30; page ms.date 2026-11-11, updated 2026-11-24 |
| W13 | Hosted agents own container/session lifecycle, identity and endpoints | [Hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents) | 2026-11-30; page ms.date 2026-11-16, updated 2026-11-24 |
| W14 | Hosted recovery leaves domain checkpoints and duplicate-side-effect prevention to applications | [Long-running agent resilience](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience) | 2026-11-30; page ms.date 2026-10-14, updated 2026-11-02 |
| W15 | ACA managed Insights destination requires local authentication and excludes metrics | [ACA OpenTelemetry data agents](https://learn.microsoft.com/en-us/azure/container-apps/opentelemetry-agents) | 2026-11-30; page ms.date 2026-03-31, updated 2026-06-04 |
| W16 | Cloud red teaming supports hosted containers with region/tool exclusions | [AI red teaming agent](https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent) `Supported agents and tools`, `Agentic risks` | 2026-11-30; page ms.date 2026-08-19, updated 2026-11-24 |
| W17 | Actual project trace query requires project, GenAI and matching-agent counts above zero | [Live project Traces](https://ai.azure.com/nextgen/r/5R68iXnQSlKoKwGiku79Ww,ama,,aif-cutover-test-rzsrg,zava-forward-agents/build/traces), POST `queryLogAnalyticsResolver`, `params.payload.query`, candidate-operation filter | 2026-11-30; metadata-only query inspection, no headers/credentials |
| W18 | Account region is `uksouth`; public access remains enabled | [ARM account resource](https://management.azure.com/subscriptions/e51ebc89-79d0-4a52-a82b-01a292eefd5b/resourceGroups/ama/providers/Microsoft.CognitiveServices/accounts/aif-cutover-test-rzsrg), `az cognitiveservices account show`, projected location/public access only | 2026-11-30; read-only CLI readback |
| W19 | Existing operation has counts 18 stored, 0 project-tagged, 4 GenAI and 2 agent-named spans | [Insights query resource](https://api.applicationinsights.io/v1/apps/ebe710dc-ee27-493e-af25-b694a53a1e13/query), `az monitor app-insights query`, exact `operation_Id=e264050648c642649bd65b77a2f6abc9`, count-only projection | 2026-11-30; successful direct query, no new inference |
| W20 | Actual project exposes `Link external agent`; catalogue is empty | [Live project Agents](https://ai.azure.com/nextgen/r/5R68iXnQSlKoKwGiku79Ww,ama,,aif-cutover-test-rzsrg,zava-forward-agents/build/agents), inspected `New agent` menu only | 2026-11-30; no creation/registration submitted |

* Helpers: none.
* Prior-history check: cloud discovery found no matching recent record and its local supplement failed on date syntax; the corrected local query found only this session. No older hosting decision is inferred from that absence.
* Provenance correction: provisional C10-C13 were external live observations, not codebase findings; their IDs are retired and replaced by W17-W20. Continue future code evidence from C14 and external evidence from W21.

### Artifact Self-Check

* Reader-first sections, evidence states, alternatives, decisions and all three waves are present.
* Every material question is answered or retains its exact live-validation gap.
* No source edit, configuration write, registration, evaluation or inference occurred.
* Source claims use stable C/W evidence IDs; transient browser/query capture is summarized without credentials or raw private telemetry.
* No migration plan/handoff is authorized. Original critique/Review outcomes and publication gates are unchanged.
* The prose detector was unavailable in the installed locations checked earlier; no automated prose score is claimed.
