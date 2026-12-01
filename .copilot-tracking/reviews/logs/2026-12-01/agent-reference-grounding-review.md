---
description: Independent implementation and acceptance review for staff reference grounding
ms.date: 2026-12-01
---

# Review: Agent reference grounding

## Executive Summary

* Assessment: two verified Medium implementation defects; the independent
  source comparison returned partial coverage. This review is closed without
  approval, not reported as a passing assessment.
* Review execution: Partial.
* Assessed outcome: Defects found.
* Validation: focused checks and native scripted-control calibration exist.
  Full external gate and hosted CI do not.
* Limits: no deployment, live gap-check invocation or serving-model quality
  acceptance. The core mypy baseline has one unrelated failure.

## What You May Not Know

Changed prompt/data bindings intentionally require renewed release evidence.
Public reference copies do not establish current legal applicability.

## Findings and Proposed Routes

<!-- rpi:review id=RV-001 -->
### RV-001 [Medium]: Optional references can crowd out case-backed chat

* Related scope: P01-T02, FR-003 and NFR-002; preserve existing case paths while
  adding bounded reference context.
* Expected behavior: account for the actual serialized prompt contribution and
  preserve a previously in-budget case-backed path when optional references
  cannot fit.
* Observed behavior and evidence: reference_grounding.py bounds the canonical
  bundle at its candidate-size check, but citation_sources returns JSON strings.
  chat_panel.py:1121 adds them unconditionally; :1143 serializes the combined
  dictionary again; :1171 returns LIMIT_REACHED for the resulting whole prompt.
  Escaping adds overhead, and no budget is reserved for case facts, history or
  question. A case-only prompt near the cap can therefore stop working solely
  because this feature is configured.
* Impact: staff can lose a previously available case answer with zero model
  calls; fail-closed output is safe but is a behavioural regression.
* Resolution condition: a near-limit case with reference grounding enabled
  retains a bounded case-backed path and explicitly discloses omitted reference
  context; measure the final serialized prompt, not only the bundle.
* Proposed destination: rpi-implement.
* Smallest useful next action: add one near-limit regression and fit optional
  references to the remaining actual prompt budget without dropping case facts
  or relaxing the hard input limit.

<!-- rpi:review id=RV-002 -->
### RV-002 [Medium]: A paid run can start before its receipt path is secured

* Related scope: P02-T01, FR-005 and NFR-003; finite opt-in execution with
  preserved, non-overwriting evidence.
* Expected behavior: an unwritable or concurrently claimed receipt destination
  fails before paid creation, and a later persistence failure leaves the
  identifiers available for recovery without resubmitting inference.
* Observed behavior and evidence: run_staff_grounding.py:237 checks existence,
  :272 calls submit, and :283 saves afterwards. submit starts the hosted run at
  :201; save opens the destination exclusively at :44. The initial existence
  test reserves nothing. A destination race or write failure can therefore
  occur only after a paid run exists, with no emitted recovery identifiers.
* Impact: evidence can be lost locally after spend, encouraging an accidental
  duplicate submission when the operator retries.
* Resolution condition: reserve and validate the destination before hosted
  side effects, preserve previous files, and expose created identifiers even
  when final receipt persistence fails. A mocked regression must show zero
  service calls when reservation fails.
* Proposed destination: rpi-implement.
* Smallest useful next action: secure the receipt before submission and test
  the collision/failure paths without paid calls.

## Parent Decision Record

### Current Disposition

* Based on events: RD-001 to RD-012.
* Original Review execution: Partial.
* Original outcome: Defects found; retained without rewriting that assessment.
* Finding decisions and next actions: RV-001 and RV-002 are corrected and
  locally tested; the bounded independent follow-up confirms both corrections.
  The remaining four boundaries are independently covered at `02c8c7199`,
  with no additional material findings. Publication remains pending.
* Decisions still needed: no new product decision or paid-run authority is
  required for the two local corrections.
* The owner explicitly authorized the synthetic-only renewal; historical
  approval is preserved, not reused. The full gate, final exact-head
  attestation and applicable hosted CI remain required before publication.

### Decision History

| Event | Subject | Decision source | Status or value | Proposed destination | Final destination | Owner | More information needed | Smallest next action | Rationale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RD-001 | Participation | user mode selection | agent-owned; walkthrough skipped-auto | none | none | RPI parent | comparison | Assess evidence | Confirmed end-to-end mode |
| RD-002 | Walkthrough | agent | skipped-auto | none | none | RPI parent | none | Decide from evidence | Retained automatic participation |
| RD-003 | RV-001 | agent | accepted | rpi-implement | rpi-implement | implementation | near-limit regression | Fit references to actual remaining budget | Parent verified assembly and limit branch |
| RD-004 | RV-002 | agent | accepted | rpi-implement | rpi-implement | implementation | mocked reservation failure | Reserve evidence before spend | Parent verified hosted-create/save ordering |
| RD-005 | Execution and outcome | agent | Partial; Defects found | none | none | RPI parent | missing coverage below | Close current assessment without approval | Do not convert a partial helper return into full conformance |
| RD-006 | Continuation | agent | required corrections and coverage retained | rpi-implement | rpi-implement | RPI parent | corrected code and remaining source evidence | Fix the two bounded defects; preserve original review | No new broad review or paid run selected |
| RD-007 | Child selection | user canvas FB-001/002 | FU-1 selected, FU-2 queued | rpi-implement | grounding-corrections, then grounding-publication | RPI parent | targeted validation | Correct defects before publication coverage | Both requested selections retained in dependency order; original review unchanged |
| RD-008 | Correction evidence | agent | RV-001/RV-002 locally corrected; independent confirmation pending | grounding-publication | grounding-publication | RPI parent | bounded independent coverage and full gate | Complete only selected FU-2 | Core 12+98, agents 8 and API 94 tests pass (one API opt-in skip); original findings/outcome retained; no new paid call |
| RD-009 | Hosted publication evidence | agent | original-head CI failed; registration corrections pass locally; prior held-out freeze correctly rejects new prompt fingerprints | grounding-publication | grounding-publication | human approval owner and RPI parent | new approved freeze, exact-head assessment and full gate | Preserve old approval; obtain direction for a new freeze | Run 46701182013; 34 provenance and 16 eval-registry/runner tests now pass; no automatic digest or human-signature refresh |
| RD-010 | Bounded independent follow-up | agent after reviewer return | both corrections confirmed; helper coverage remains Partial | grounding-publication | final exact-head publication assessment | RPI parent | unread release/worker boundaries and newly changed provenance code | Carry exact remaining boundaries, not another broad Review | Additional candidates do not demonstrate a violation of the accepted correction conditions; original Review remains Partial/Defects found |
| RD-011 | Synthetic freeze renewal | owner form response | explicitly authorized for unchanged synthetic cases and thresholds only | grounding-publication | P04-T01 | owner and implementation | independent and full publication evidence | Preserve the historical manifest and separately pin the renewal | Exact owner response and UTC recording time retained in the renewal decision packet; no new labelling, legal or production approval |
| RD-012 | Remaining independent coverage | independent code-review agent | Complete for four remaining boundaries at 02c8c71991272a2a301034dd2504c6cef166b31c; no additional material findings | grounding-publication | P04-T02 | RPI parent | full gate, exact-head attestation and hosted CI | Commit this evidence and validate the final candidate | Release callee, worker prefix, provenance/version handling and renewal all read within 12 calls; original Review outcome preserved |

## FU-2 Supplemental Evidence

The same reviewer returned Partial at its stated budget bound. It confirmed the
two corrections, the no-case profile restriction and release/worker callers.
It did not independently assess the release callee, the worker task-binding
prefix or the newly changed provenance code. Those remain explicit boundaries
for the final exact-head assessment, not an accepted full source review.

Parent comparison fills the factual trace without calling it independent:
dispatch.py:269 binds message.task before build_request; assistant_release.py:140
invalidates changed bindings and :144 selects against the supplied binding.
chat_panel.py:1170 restores only the source block, retaining history; :1257
still compares current case sources after reference omission, and parse_reply
uses the restored allowed source set. Existing hard caps remain in place.

No additional required defect was promoted from the returned candidates:

* R9's request for on-disk recovery IDs and atomic replacement goes beyond the
  accepted condition to reserve initial evidence and expose identifiers on
  final-write failure. Flushed stdout satisfies that condition. Additional
  durable recovery is an optional unselected improvement, not an asserted pass.
* R8's explicit scenario/origin mapping in hosted output is retained as an
  optional improvement; the reviewer did not verify returned-field behaviour.
  Current scripted calibration does not establish serving-model quality.
* R10's conservative unknown submission state does not claim successful spend.
  C16 concerns fallback turns; the accepted plan requires omission disclosure
  in an answer, which the implementation and regression provide.
* Broader historical candidates were already triaged. They are not reopened
  without new evidence.

### Independent completion at 02c8c7199

A narrower read-only assessment by `grounding-publication-boundary-review`
covered all four remaining boundaries at
`02c8c71991272a2a301034dd2504c6cef166b31c` within 12 tool calls. No required
boundary remained unread and no additional material finding was returned.

* The actual release callee is in
  [src/core/src/zava_forward/core/assistant_release.py](../../../../src/core/src/zava_forward/core/assistant_release.py),
  not the nonexistent agents-directory path in the dispatch brief. It
  invalidates changed bindings and selects against the supplied binding.
* The worker prefix uses `message.task` and checks its contract before
  constructing the immutable snapshot request.
* Recursive privacy scans remain unconditional. Nested-marker mutation,
  exact JSON registry/file/version comparisons and local-only rubric version
  removal were independently checked.
* The historical manifest equals the parent implementation, including its
  approval. Both pinned digests match. The renewed manifest retains all 16
  cases, expected outcomes and thresholds, changes exactly five prompt
  fingerprints and records the owner's new synthetic-only authorization.
  Drift, tampering, live-mode and isolation checks remain effective.

This is the completion of the named publication gaps, not another broad RPI
Review or approval of serving-model quality. No model or paid evaluator was
called. The original Partial/Defects found assessment remains historical
evidence. The full private-Python gate is still unrun.

## Validation Evidence

This table and the following risks retain the original Review state. The
current follow-up disposition is recorded above in the Parent Decision Record
and FU-2 supplemental evidence.

| Command or evidence | Scope | Status | Summary |
| --- | --- | --- | --- |
| API unittest chat/accessibility/content/gap-check selectors | Staff API/UI and trace | Passed | 142 tests, one opt-in skip |
| API unittest grounding/LawStore selectors | Retrieval and source scope | Passed | 45 tests, 14 SQL opt-in skips |
| Core unittest chat/routing/contracts selectors | Staff contracts | Passed | 98 tests |
| Agents native-runner unittest selector | Evaluation tooling | Passed | Six tests |
| Ruff lint and configured formatting | Modified Python | Passed | Existing legacy format exclusions preserved |
| Bare agents/API mypy | Component types | Passed | 72/392 files |
| Bare core mypy | Component types | Failed | Existing device_provision.py:127 unused-ignore in HEAD |
| Dataset validator and privacy/secret scans | Synthetic fixtures and receipts | Passed | Valid JSON/CSV; no pattern finding |
| Employee-chat Chromium/axe harness | Synthetic UI journey | Passed | Keyboard, focus, reflow, async states; no dialog axe violation |
| Foundry rubric version 2 | Scripted control calibration | Passed | Positive accepted, unsafe negative rejected; no errors |
| Full external gate | Pre-publication | Unavailable | Not yet run at committed tip |
| Hosted CI and human approval | Publication | Unavailable | No push/PR |

## Risks, Blockers, and Residual Work

* Publication remains gated on a complete external receipt, exact-head
  independent assessment, hosted CI and owner approval to push.
* No original implementation marker remains unchecked.
* Additional serving-model judging or live smoke needs separate finite authority.
* Two accepted local defects remain unresolved. The current review did not
  finish independent comparison of worker captured-snapshot consumption,
  release/admission internals or no-case skill/routing behaviour. These are
  unassessed boundaries, not demonstrated additional defects.

### Review execution delay

The session log records the independent review task from 15:55:47Z to
17:01:24Z, about 65.6 minutes. The reviewer made 264 tool calls: 127 reads,
75 searches, 59 shell calls and three file searches. No long-running individual
reviewer tool explains that interval; continued exploration did. The parent
used a synchronous task call and did not impose an elapsed-time stop.
At the owner's request, the parent instructed the same reviewer to stop all
exploration and immediately return existing verified findings. No replacement
review or additional lane was started.

## Review Record

### Scope and Evidence

* Task ID: agent-reference-grounding.
* Review date: 2026-12-01.
* Review scope: full P01/P02 implementation; no operational activation.
* Review depth and provenance: standard, default.
* Candidate identity: feat/agent-reference-grounding, staged and unstaged
  changes plus new files against c96b4d0d9fc6e1fe5e2ee10f47087ff804a0b120.
  Concurrent commit 6cc953f5ce0f80f76ef66893b3248cd7e38354f7 adds only a
  grounding-document-popup/sketch-structure.md proposal under tracking;
  that separate sketch is excluded. No candidate source file changed in it.
* Review execution: Partial.
* Helper use: one independent context-heavy runtime/evaluation source lane;
  effort/model from agent/harness defaults. Parent retains plan, critique,
  business-source alignment and decision ownership.
* Plan: .copilot-tracking/plans/2026-12-01/agent-reference-grounding-plan.md.
* Plan critique: .copilot-tracking/reviews/plans/2026-12-01/agent-reference-grounding-plan-critique.md.
* Changes: .copilot-tracking/changes/2026-12-01/agent-reference-grounding-changes.md.
* Research: .copilot-tracking/research/2026-12-01/agent-reference-grounding-research.md.

### Opening Review State

* Goal: assess the implementation against bounded retrieval, provenance,
  case/reference separation, permissions, source drift and evaluation contracts.
* Readiness: plan markers and changes record reconciled; original critique and
  all three calibration outcomes retained.
* Acceptance basis: FR-001 to FR-005, NFR-001 to NFR-003, PC-001 and PC-002.
* Boundary: this task's changed/new files and direct caller contracts only.
* Authority: parent owns findings, outcomes, routes and continuation.
* Initial blockers: full publication validation is outstanding; this does not
  prevent a scoped implementation assessment.

### Acceptance and Change Coverage

| Requirement or scope | Evidence | Assessment | Rationale |
| --- | --- | --- | --- |
| P01-T01/FR-001/002/NFR-001 | reference_grounding.py ReferenceGrounding.__call__, citation_sources; LawStore.search | Consistent in inspected boundary | Public scoped retrieval, admission matrix, provenance and explicit gaps; no network fetch |
| P01-T02/FR-003/NFR-002 | chat_panel.py reference assembly and MAX_INPUT_CHARS branch; specialist attach_snapshot/signature | Gap | RV-001; worker consumption and release internals remain unassessed |
| P01-T02/PC-001/002 | visible_notice, attach_snapshot unknowns and ChatPanel completion-time bundle comparison; focused regressions | Consistent in inspected boundary | Mandatory caveat and changed-source withholding are present; no claim of an atomic cross-store transaction |
| P02-T01/FR-004 | Confirmed 30-case JSON, preparation tests and deterministic composition regressions | Met for authoring/regression scope | Mutations and retrieval failures tested at unit level; all 30 serving-model responses were not generated or judged |
| P02-T01/FR-005 | run_staff_grounding.py submit/main/save and three calibration receipts | Gap | Native execution and mappings work; RV-002 concerns evidence persistence |
| P02-T02/NFR-003 | Changes Validation and final command list | Met for development; publication open | Focused results distinguish passed checks from skips and baseline failure |
| PRD FR-055, docs/prds/zava-forward-retrofit-programme-demonstrator.md | Source row; ChatPanel generation branch and sourceLine | Consistent in inspected change | Case/task/source attribution remains; RV-001 addresses availability at the cap |
| PRD FR-058, same PRD | Source row; pre-retrieval refusal order, INSTRUCTIONS and neutralised sources block | Consistent in inspected change | No new action, consent or communication authority |
| PRD AC-104, same PRD | Source row; unchanged versioned LawStore, metadata and partial/unreviewed caveats | Consistent in inspected change | No approved rule is overwritten or activated; not an operational acceptance claim |
| BRD FR-043, docs/brds/agentic-retrofit-programme-brd.md | Source row; changed prompt/data bindings and eval limits | Consistent within change | No register/report acceptance or model-quality claim; release evidence needs renewal |
| BRD RULE-022, same BRD | Source row; synthetic-only scope and retained human gates | Consistent within change | No live personal-data processing or resident automation authorized |
| Source-scope/caption/rubric plan updates | Changes Implementation-Time Plan Updates | Reconciled | Directly coupled corrections preserve scope; paid extensions were explicitly confirmed |

### Critique and Follow-Up Assessment

The original Complete/Revise critique and two Medium findings remain preserved.
The visible notice and completion-time reference comparison were found in the
implementation and covered by the focused tests.
Both authorized rubric corrections retain the original failed outcomes. No
optional cleanup work was selected. The cited PRD is in-review and the BRD is
draft, neither superseded; neither is operational approval. No business-source
requirement was changed.

Candidate triage did not turn speculative requirements into defects. Filtering
historical/consultation/future sources is explicit in the plan, source scope is
already applied before SQL limiting, and generic exclusion notices satisfy the
current disclosure wording. A status/gap citation is intentionally distinct
from an assertion that a live law applies. Date-driven invalidation is expected,
not evidence of a nondeterministic stored snapshot. Unchanged scheduling guards
and explicit retrieval-error propagation were not promoted to task defects.
SME flags, caller-declared origins and per-invocation limits are disclosed
authoring limitations, not claims of human approval or aggregate spend control.
The suggested item-limit test issue was not confirmed: the row-count condition
executes before duplicate-ID checks. Actual input-to-response mapping is direct.

### Reviewer Self-Check

* Two substantive findings were verified at their cited source locations;
  speculative and out-of-scope candidates were not promoted.
* Original calibration failures, critique outcomes, test skips and the baseline
  mypy failure remain visible.
* Missing independent coverage is explicit. No exact-head, production,
  serving-model quality or complete review claim is made.
* This stage changed only this review record and parent workflow state; it did
  not execute tests, change source or start another review.
