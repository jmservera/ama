---
description: Evidence for staff-agent regulatory grounding, Decision gap-check traces and Foundry rubric evaluations
ms.date: 2026-12-01
---

# Task Research: Agent reference grounding

| Field | Value |
| --- | --- |
| Date | 2026-12-01 |
| Researcher | RPI Research |
| Output mode | convergence |

## Executive Summary

Research is complete for implementation planning. No instrumented gap-check
invocation is evidenced in the checked window; ordinary ingestion works.
The existing versioned LawStore is the source layer to reuse for bounded,
cited reference context in staff generation. Hosted judge compatibility and
cost authorization remain separate validation gates, not reasons to fabricate
an evaluation result.

## What You May Not Know

Earlier inspection found a separate regulatory chat service. Its suitability for
reuse and its current source authority need verification before adding retrieval.

## Findings

### F1: No instrumented gap-check invocation was found

The read-only diagnostic queried AppDependencies and AppRequests for the fixed
UTC window 2026-11-29 15:14:52 through 2026-12-01 15:14:52. It found zero gap-check
workflow or Decision model spans, but 196 Employee assistant workflows and 68
correlated model spans. Both external catalogue registrations match their stable
agent IDs and current ingestion is arriving.

Account ModelRequests metrics record five Decision requests on 30 November
(three 200s and two 429s), all before the tracing commit at 20:39:10Z. There is no
evidence supporting an infrastructure repair. One bounded synthetic invocation
would distinguish current abstention from a model attempt.

* Questions: Q1.
* Evidence state: evidence-backed finding for the fixed window, not proof no call
  ever occurred.
* Evidence: C1, read-only diagnostic returned by gap-trace-diagnosis.
* Confidence and limits: high for aggregate counts and source mapping; live smoke
  not run and historical metric callers unknown.

### F2: The source corpus exists, but staff generation does not consume it

LawStore already imports immutable regulatory snapshots, splits provisions,
indexes current versions and returns status, review state, caveats and gaps.
The separate extractive RegulatoryChat is restricted to two source-lookup purposes
and approved synthetic cards. Reusing its full admission path would not cover
the five staff specialists. A shared bounded adapter can reuse LawStore retrieval
without changing rule activation or claiming the seed sources are reviewed.

* Questions: Q2, Q3.
* Evidence state: evidence-backed finding.
* Evidence: C2-C4.
* Confidence and limits: source inspection; live corpus contents not queried.

### F3: Foundry has native rubric evaluators, but judge compatibility needs proof

The current official quality-rubric documentation supports manually versioned
boolean rubrics and evaluation of inline data. Generation and scoring are
different operations; scoring requires a deployment and incurs inference costs.
The live account has standard nano, resident mini, Decision and gpt-6.2-sol
deployments. None appears in the page's explicit supported-judge table.
Do not silently treat an available deployment as a supported judge.

* Questions: Q4, Q5.
* Evidence state: evidence-backed API contract; compatibility unresolved.
* Evidence: W1-W2, C5.
* Confidence and limits: official documentation checked 2026-12-01; service
  capability must be tested before a hosted-success claim.

## Recommendation and Alternatives

Select a shared read-only grounding adapter over the existing LawStore. Attach
bounded task-relevant provisions, provenance, authority, effective/retrieval dates,
completeness and review caveats to specialist snapshots and Employee chat sources.
Keep current-case facts distinct from reference information and preserve all
existing release, privacy and approval controls. Reference copies do not activate
legal rules. Return explicit source gaps rather than filling them from memory.

Reject copying the whole knowledge base into prompts or runtime images: it would
include irrelevant, private or superseded material and bypass the existing
versioned source store. Do not widen the separate extractive regulatory service's
admission boundary.

## Scope and Questions

* Goal: provide cited, source-grounded staff assistance and make Decision
  gap-check execution observable.
* Audience: the synthetic Zava Forward demonstrator's staff team.
* In scope: five specialists, Employee assistant, gap-check telemetry, approved
  public reference sources, focused tests and synthetic evaluation fixtures,
  Foundry evaluator compatibility and bounded execution.
* Out of scope: resident-answer redesign, private data, automatic legal decisions,
  unrelated UI, infrastructure changes and unapproved remote publication.
* Criteria: source provenance, authority, effective dates, citations, abstention,
  task isolation, permission and privacy boundaries, explicit failure reporting,
  trace correlation and reproducible evaluation results.
* Requested output: implementation after research and planning, with tests and
  evaluation evidence. This artifact supports planning.

| ID | Question | Source | Status |
| --- | --- | --- | --- |
| Q1 | Did gap-check run, and are its spans correctly attributed and queryable? | User | open |
| Q2 | What grounding already exists and how can staff paths share it safely? | User and earlier source inspection | open |
| Q3 | Which public reference content is authoritative enough for this bounded use? | Repository evidence rules | open |
| Q4 | What Foundry rubric API, evaluator model and permissions are available now? | User-linked Microsoft Learn page | open |
| Q5 | Which synthetic tests and evals demonstrate grounding and refusal behaviour? | User | open |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Rationale | Evidence | Impact |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | End-to-end automatic progression | confirmed | user | Working-mode form | User response 2026-12-01 | Continue through eligible phases |
| D2 | Staff grounding only; resident path unchanged; at least 30 synthetic cases and five staff populations | confirmed | user | Evaluation scope form accepted | User response 2026-12-01 | Fixture generation eligible after planning |
| D3 | No automatic push or shared-resource mutation | confirmed | constraint | Repository safeguards | Repository instructions | Request exceptional consent when needed |
| D4 | Reuse LawStore with a bounded adapter, not raw filesystem retrieval | selected | agent | C2-C4 and F2 | Existing source/version/citation boundary | Preserve source controls |
| D5 | Full validation tier | selected | constraint | Cross-cutting runtime grounding affects legal-information and prompt safety boundaries | Repository gate classification | Full external receipt required before publication |

## Risks and Open Questions

* Existing source snapshots may be historical, stale or not licensed for full
  redistribution. Current-use classification and source restrictions must survive retrieval.
* Successful traces do not prove successful inference, and offline evaluations
  do not prove hosted or human acceptance.
* Foundry evaluation capacity, costs and preview APIs are not yet verified.

## Planning Readiness and Next Step

| Field | Record |
| --- | --- |
| Research disposition | executed |
| Decision participation | agent-owned, user-selected end-to-end mode |
| Planning Readiness | Ready; C1-C5 and W1-W2 establish the implementation boundaries |
| Research depth and helpers | Wider, deeper and contrarian waves completed; one read-only diagnostic helper for trace source and live metadata |
| Blockers | Hosted evaluator judge compatibility, paid-run consent and live smoke remain validation gates |
| Output mode and planning support | convergence; supports planning after evidence |
| Continuation owner | Automatic RPI parent |
| Required gates | Preserve legal and privacy boundaries; tier classification pending |
| Next action | Automatic transition to Plan; no routine phase approval needed |
| Primary evidence file | .copilot-tracking/research/2026-12-01/agent-reference-grounding-research.md; date from current user message |

## Research Record

### Method and Boundaries

| Field | Record |
| --- | --- |
| Posture | balanced, default; adjacent discovery limited to grounding and trace dependencies |
| Helper lane effort | auto; no helpers selected |
| Completion basis | Answer Q1-Q5 with verified sources and complete wider, deeper and contrarian waves |
| Explicit limits | No unapproved paid evaluation, public content release, push or live configuration change |
| Candidate areas | core regulatory chat/retrieval, assistants, chat panel, telemetry, tests, agents evals, infra monitoring runbooks, public Microsoft Learn |
| Evidence root | .copilot-tracking/research |
| Prior knowledge | Earlier source walkthrough identified prompts and Decision gap-check; revalidate current files |

### Extensions and Participation

* Selected: repository guidance, RPI Research, evaluation-design for fixture
  scoping and metrics, telemetry-foundations for privacy-preserving spans.
* Skipped: web-design skills; no web edits are proposed.
* Participation: agent-owned research under confirmed end-to-end scope; evaluation
  interview confirmation and exceptional actions remain explicit checkpoints.

### Research Cycle Log

#### Cycle 1

##### Wave 1: Wider

* Compared the staff prompt path, existing LawStore and extractive regulatory
  service, telemetry ingestion and official Foundry rubric documentation.
* Reflection: reuse the existing versioned corpus; do not duplicate regulatory
  snapshots or copy the whole knowledge base into an image.

##### Wave 2: Deeper

* Verified LawStore.search returns current-version excerpts but does not itself
  exclude historical source statuses, and seeded versions are not_reviewed.
* Verified the API already composes a LawStore separately from staff generators.
* Reflection: source eligibility, bounded context, explicit missing-source
  outcomes and prompt/version binding are required at the shared adapter.

##### Wave 3: Contrarian

* The earlier blanket assumption of no regulatory retrieval is false: the
  extractive service already exists, though it is not the staff generation path.
* A missing Foundry trace is not a broken collector: historical Decision calls
  predate instrumentation and current Employee traces arrive.
* An available model is not necessarily a supported evaluator judge.
* Reflection: avoid infrastructure changes and preserve existing case authority.
  Final source/contract inspection confirms the bounded adapter approach.

##### Synthesis and Re-entry

* Accepted: reuse LawStore, preserve status caveats, bind reference content to
  snapshots and prompt versions, and test actual composition and citations.
* Rejected: collector changes without failure evidence and unfiltered full-corpus
  prompt injection.
* Deferred: hosted scoring until the service accepts a judge and bounded costs
  are authorized. Native evaluator metadata listing is reachable.
* No further research cycle is needed for planning. Service-specific failures
  during implementation can justify a bounded new investigation.

### Evidence Log

| ID | Claim or finding | Source |
| --- | --- | --- |
| C1 | No post-instrumentation gap trace evidenced; shared ingestion works | Read-only diagnostic, fixed UTC window above; gap_check.run, Ai.decision, collector and catalogue registrations |
| C2 | Versioned corpus, current-version index and caveated search already exist | src/core/src/zava_forward/core/lawstore.py: LawStore.seed, search, provision |
| C3 | Existing extractive retrieval has narrow card admission | src/core/src/zava_forward/core/regulatory_chat.py: RegulatoryChat.bundle |
| C4 | Authority hierarchy and partial/licensed source boundaries | docs/reference/regulatory/README.md: Authority and Use; Agent Retrieval and Answer Controls |
| C5 | Four model deployments observed | az cognitiveservices account deployment list, 2026-12-01 |
| W1 | Native quality, safety and task rubric families | https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators, retrieved 2026-12-01 |
| W2 | Manual boolean rubric schema and inline evaluation API | https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/quality-rubric-evaluators, retrieved 2026-12-01 |
| W3 | Safety and Quality Standard public landing page remains available | https://www.gov.uk/government/publications/safety-and-quality-standard, retrieved 2026-12-01; guessed child URL returned 404 |
| W4 | Wave 3 landing page says closed to applications, updated 2026-07-01 | https://www.gov.uk/government/publications/warm-homes-social-housing-fund-wave-3, retrieved 2026-12-01; no snapshot or live rule changed |
| W5 | MEES government response remains final policy, not commencement evidence | Official outcome URL in the regulatory register, retrieved 2026-12-01 |
| W6 | REST evaluator create-version endpoint is POST /evaluators/{name}/versions?api-version=v1 | Azure SDK for Python main, operations/_operations.py build_evaluators_create_version_request, retrieved 2026-12-01 |

### Artifact Self-Check

Scope, findings, alternatives, constraints, evidence and all three waves were
checked. Source inspection and read-only live metadata support planning, not
implemented grounding or hosted evaluation success. The research-only boundary
held. Q1 has a bounded live-smoke limitation; Q4 retains judge compatibility as
a validation prerequisite. No human legal, privacy or operational approval is
claimed.
