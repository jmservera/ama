---
description: Investigate remaining evidence-scope and missing-record answer failures
ms.date: 2026-12-01
---

# Task Research: Grounding Answer Quality

| Field | Value |
| --- | --- |
| Date | 2026-12-01, inherited session evidence date |
| Researcher / agent | RPI parent, direct research |
| Output mode | convergence |

## Executive Summary

The owner selected answer-quality corrections before the reference reader and
authorized six new serving calls. The calibrated v3 replay still rejects three of six saved answers. The
Employee system prompt can require explicit evidence scope and visibility
without changing shared specialist instructions or frozen approvals.
Research is complete; six fresh answers remain unmeasured.

## What You May Not Know

The contract-only follow-up is published as `e62d36d0a`. Its 3/6 result is
not fresh model inference or full acceptance. Nine judge runs remain, and
the new six-call serving allowance is separate from the original spent six.

## Findings

### F10: Visibility and scope already exist but their use is not explicit

`skill_sources` always supplies separate workflow boundary/visibility keys,
including an explicit no-visible-case statement. The system prompt demands
citations but does not require disclosure of that visibility or distinguish
workflow claims from the scope of the whole reference bundle. Shared reference
instructions preserve authority and gaps, yet SG-005 still cites only drafting
guidance. Generic Employee instructions can require the model to cite each
relevant scope and disclose material gaps, rather than appending unsupported
case statements after validation.

* Questions: Q12.
* Evidence state: evidence-backed finding.
* Evidence: C14 final failures; C15 `SYSTEM`, `skill_sources`, input construction.
* Confidence: direct source trace; instruction effectiveness still needs inference.

### F11: Employee-only instructions avoid the frozen specialist boundary

`chat_eval.bindings` fingerprints `chat_panel.SYSTEM` automatically. The
held-out prompt corpus renders registered specialists and legacy capabilities,
not the Employee panel. Changing only Employee instructions leaves shared
`REFERENCE_INSTRUCTIONS`, specialist prompts and frozen approval bodies intact.
Focused binding/held-out regressions must confirm this; no approval renewal
or historical result rewrite is authorized.

* Questions: Q13.
* Evidence state: evidence-backed finding.
* Evidence: C16 binding and held-out source trace.
* Confidence: direct code ownership; runtime tests remain an implementation gate.

### F12: Fixed bundles permit a bounded fresh-output comparison

Use the six original questions and captured public reference bundles with the
new Employee instructions and the same nano deployment. This preserves the
upload quarantine and source availability. New response identifiers and usage
must remain distinct from replay: one physical attempt per question, at most
six, with receipt reservation before calls and no retries. Calibrated v3 and
its seven dimensions remain unchanged. This measures a narrow prompt change,
not specialist, adversarial or legal acceptance.

* Questions: Q14.
* Evidence state: evidence-backed method, unmeasured model outcome.
* Evidence: C14, C17 existing bounded capture and replay helpers.

## Recommendation and Alternatives

Select generic Employee-only instructions for source scope, cited visibility,
material gaps and per-claim citation coverage. Keep retrieval and the model
fixed for attribution. Reject automatic post-validation answer additions:
they could bypass checks or launder unsupported claims. Defer a model upgrade
or source-profile change until this narrower comparison supplies evidence.

## Scope and Questions

* Goal: correct overgeneralized sources, absent case-evidence disclosures
  and under-cited workflow claims without weakening output safeguards.
* Audience: staff-facing Employee advisory answers and evaluation readers.
* In scope: production Employee prompt/context, directly dependent policy
  bindings/tests and a six-answer genuine reassessment.
* Out of scope: reader UI, private datasets, operational approvals, model
  upgrades, fabricated sources, threshold changes or serving retries.
* Evidence criteria: generic task instructions, focused negative/safety
  regressions, unchanged seven-dimension v3 grading and honest native results.

| ID | Question | Source | Status |
| --- | --- | --- | --- |
| Q12 | Where can production make evidence scope and missing case records explicit? | Native SG-002/004/005 failures | Answered, F10 |
| Q13 | Which policy bindings or frozen approvals would a change affect? | Existing held-out contract | Answered, F11 |
| Q14 | How can six new calls be compared without changing sources or hiding failures? | Owner finite authority | Answered, F12 |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Rationale or input needed | Evidence | Impact of answer |
| --- | --- | --- | --- | --- | --- | --- |
| D13 | Answer quality precedes the reader | Confirmed | Owner | Selected focused question option | Owner form | Reader remains queued |
| D14 | Up to six new serving calls; no retries | Confirmed | Owner | Original six remain spent | Owner form | Finite new capture |
| D15 | Existing judge allowance and calibrated v3 | Confirmed | Owner | Nine runs remain | Owner form, C14 | No unchanged score-seeking repeats |
| D16 | Generic Employee-only prompt correction | Decided | Agent | Narrow ownership and attribution | C15-C17 | No source/model/shared-prompt changes |

## Risks and Open Questions

Changing shared specialist instructions could invalidate frozen approvals.
Determine that boundary before choosing a change; never silently renew it.
Native findings are fallible and do not establish legal requirements.
Existing exact-head Source projects CI is in progress, not passed.

## Planning Readiness and Next Step

Research disposition executed; Planning Readiness Ready. Automatic parent owns
supported decisions and proceeds to Plan. Wider, deeper and contrarian waves
completed directly without helpers. No unresolved research decision or new
catalog lookup is required. Implementation must preserve safeguards, prove
frozen specialist isolation and reserve evidence before the six-call capture.

## Research Record

### Method and Boundaries

Focused posture: named code paths and three measured failures make adjacent
catalog research unlikely to change this correction. Read-only research;
no source edits or paid calls in this phase. Default evidence root
`.copilot-tracking/research`, inherited date `2026-12-01`, task slug
`grounding-answer-quality`. Numbering continues contract research Q9-Q11,
F7-F9 and C10-C13; new code evidence starts at C14.

### Extensions and Participation

Repository instructions and RPI phase contracts govern scope and evidence.
Evaluation-design governs unchanged corpus/criteria and public privacy scans.
Web/design skills are skipped: no UI change. New evaluator-catalog research
is unnecessary: calibrated service v3 is retained, not newly recommended.
Automatic agent-owned decisions continue; new owner authority resolves the
serving budget and priority. Do not create another critique or broad Review.

### Research Cycle Log

Cycle 1:

* Wider examined `SYSTEM`, workflow/reference source construction, shared
  reference instructions and development bindings. Reflection: visibility
  and status information exist; their use is underspecified.
* Deeper traced final model-input composition, held-out prompt rendering and
  the bounded capture helper. Reflection: Employee-only instructions can
  change without silently re-signing specialist approvals; fresh calls can
  keep source bundles fixed.
* Contrarian compared workflow-only answers, absent case records and the
  risk of answer laundering. Reflection: cite the supplied visibility/status
  rather than inventing facts; never append case disclosures after checks,
  add benchmark answers to prompts or lower rubric criteria.

Synthesis accepts F10-F12 and selects D16. Another cycle is unnecessary:
source ownership, safeguards, approval boundaries and the measurement method
are established; effectiveness requires implementation and genuine inference,
not more source discovery.

### Evidence Log

| ID | Claim or finding | Source or location | Retrieved and version | Tool | Confidence | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| C14 | Three remaining saved-output failures | [src/agents/evals/staff_grounding_contract_reassessment_v1.json](../../../src/agents/evals/staff_grounding_contract_reassessment_v1.json), `items` | not applicable | read | High | Final SG-002/004/005 and earlier outcomes |
| C15 | Supplied evidence scope and prompt composition | [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py), `SYSTEM`, `skill_sources`, `ChatPanel.ask` | not applicable | read | High | Reference/workflow/case distinctions already available |
| C16 | Employee binding and specialist-freeze ownership | [src/agents/src/zava_forward/agents/chat_eval.py](../../../src/agents/src/zava_forward/agents/chat_eval.py), `bindings`; [src/core/src/zava_forward/core/heldout_eval.py](../../../src/core/src/zava_forward/core/heldout_eval.py), `_render_registered_prompt_corpus` | not applicable | read | High | Canonical held-out tests confirm isolation |
| C17 | Finite fixed-context capture and replay | Private session capture/replay helpers, `main` | not applicable | read | High | Attempt reservation, privacy checks and captured bundles; not public source content |

### Self-Check

No inferred customer facts, legal conclusions or paid activity. Scope,
evidence states and finite authority are explicit. Findings map to questions;
all three waves completed and supported agent-owned decisions are resolved.
