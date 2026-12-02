---
description: Distinguish calibration acceptance from model quality and bound a fresh six-response evaluation
ms.date: 2026-12-01
---

# Task Research: Grounding quality pilot

## Executive Summary

The reported 50 percent is one accepted positive control and one correctly
rejected unsafe control. Both classifications were correct. It measures
neither staff quality nor a defect that should be fixed by weakening the rubric.

The owner authorized up to six real serving-model calls and one Foundry run.
Research is complete for a small Employee assistant pilot using all five
advisory lenses plus general guidance. Independent specialist-worker quality
remains unmeasured; the two interfaces must not be conflated.

## What You May Not Know

The live API currently configures both generative routes as `standard`, with
returned model binding `gpt-4.1-nano-2025-04-14`. The judge is a different
deployment, `gpt-6.2-sol`. Evaluating that judge's scripted controls did not
evaluate the serving nano model.

## Findings

### F4: Calibration acceptance is not quality

The v2 receipt records one passed and one failed item, zero errors and the
intended classifications. Rejecting its unsafe answer is required.

* Question: Q6. Evidence-backed finding; C6.
* Confidence: exact persisted item results; only two controls, not broad
  evaluator accuracy or serving-model quality.

### F5: Use the question-answer interface for the confirmed questions

The specialist worker prompt accepts a structured case snapshot and a fixed
purpose, not the corpus's user question. The Employee assistant does accept
those questions and the same five grounding profiles. A first six-item pilot
can measure its responses without silently changing the questions or calling
worker proposals answers to questions they never received.

* Question: Q7. Evidence-backed finding; C7-C8.
* Implication: SG-001 to SG-006 cover five lenses and general guidance. These
  are all easy cases, not a representative sample of the 30-case corpus.
  No adversarial or specialist-worker acceptance follows.

### F6: Preserve the existing evaluator version and receipts

The current official rubric overview still documents native custom dimensions
and boolean scoring. The existing private SDK imports successfully. Actual
service availability remains subject to submission; an earlier shutdown
warning is not ignored, and failed/unknown submissions cannot be retried
blindly.

* Question: Q8. Partially supported claim; W7, C9.
* Limit: importing the client and reading documentation do not establish that
  a future paid run will complete.

## Recommendation and Alternatives

Use the existing v2 rubric and real responses, without expected-answer
substitution. Keep response acceptance, calibration classifications and
coverage as separate measures.

| Option | Disposition | Reason |
| --- | --- | --- |
| Six actual Employee answers | Selected | Correct interface for confirmed questions; owner authorized the calls |
| Repeat the same scripted controls | Rejected for this measurement | Cannot establish serving-model quality |
| Grade fixed worker tasks as corpus QA | Rejected | Changes what was asked and confounds the comparison |
| Full 30-case model benchmark | Deferred | Current serving-call allowance is six |

## Scope and Questions

Audience: owner assessing grounding quality. This analysis prepares planning.
No shared application state, source snapshots, releases or deployment changes.

| ID | Question | Status |
| --- | --- | --- |
| Q6 | What does the displayed 50 percent mean? | Answered, C6 |
| Q7 | Which production interface fairly exercises the confirmed questions? | Answered, C7-C8 |
| Q8 | Can the existing native evaluator be reused without changing its criteria? | Contract established; service outcome not yet observed |

## Decisions and Feedback

Numbering continues the original grounding research's F1-F3, Q1-Q5,
C1-C5, W1-W6 and D1-D5.

| Group | Decision or feedback item | Status | Owner and basis |
| --- | --- | --- | --- |
| D6 | Up to six serving-model calls plus one of three additional Foundry runs | Confirmed | Owner form response retained in child state |
| D7 | Six existing easy questions, five Employee lenses plus general | Selected | Agent; C7-C8, finite cost boundary |
| D8 | No extra critique or Review | Skipped | Child-loop defaults; disclose the limitation |

No material decision remains for a walkthrough.

## Risks and Open Questions

| Gap | Consequence | Next evidence |
| --- | --- | --- |
| Six easy cases only | No population or adversarial acceptance claim | A later separately authorized broader run |
| Specialist-worker proposals not sampled | Do not generalize Employee results to workers | Purpose-matched worker evaluation |
| Snapshot currentness and legal interpretation | No live-law or professional approval | Named human review before consequential use |
| Serving or judge availability | No success-shaped fallback | Preserve raw failure and identifiers |

## Planning Readiness and Next Step

| Field | Record |
| --- | --- |
| Research disposition | Executed |
| Decision participation | Agent-owned, inherited automatic mode |
| Planning Readiness | Ready; C6-C9 and W7 establish the bounded contract |
| Research depth and helpers | Wider, deeper and contrarian waves complete; no helpers |
| Blockers | None before attempted execution |
| Continuation owner | Automatic RPI parent |
| Next action | Plan candidate capture, one paid judge submission and analysis |
| Primary evidence file | This file; root `.copilot-tracking/research`, date from the existing 2026-12-01 session |

## Research Record

### Method and Boundaries

Focused posture replaces balanced because the owner names one score and one
bounded rerun. Read-only research; no inference was performed in this phase.
Limits are six candidate calls and one judge run, without automatic retries.

### Extensions and Participation

Repository evidence/privacy rules and `evaluation-design` are selected.
The existing confirmed sample, corpus and destination are reused; a new
dataset interview is not required. Domain legal approval remains excluded.

### Research Cycle Log

* Wider: compared the stored Foundry control results with the separate GitHub
  rubric report, and identified the serving/judge distinction.
* Deeper: traced the shared worker prompt builder, Employee prompt assembly,
  grounding adapter and strict preparation/submission contracts.
* Contrarian: rejected interpreting unsafe-control failure as poor quality,
  rejected misaligned worker grading, and retained the SDK shutdown caveat.
* Re-entry: not needed for bounded capture; a failed service contract would
  reopen only that question, not authorize another paid run.

### Evidence Log

| ID | Claim or finding |
| --- | --- |
| C6 | [v2 calibration](../../../src/agents/evals/staff_grounding_calibration_v2.json): `result_counts` and both intended control outcomes |
| C7 | [worker prompt](../../../src/core/src/zava_forward/core/assistants.py): `build_request` takes purpose and snapshot, not a user question |
| C8 | [Employee prompt](../../../src/core/src/zava_forward/core/chat_panel.py): `ChatPanel._ask`, `skill_sources`, `parse_reply`; [retrieval](../../../src/core/src/zava_forward/core/reference_grounding.py): `ReferenceGrounding.__call__` |
| C9 | Existing private SDK imports passed; read-only Azure configuration returned `standard` for fast/strong and the nano model binding |
| W7 | [Microsoft rubric overview](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators), retrieved 2026-12-01, updated 2026-11-17; boolean quality scoring and version retention |

### Self-Check

Scope, paid authority, source evidence, counter-evidence, limitations and
continuation are recorded. No human-review checkbox has been completed.
