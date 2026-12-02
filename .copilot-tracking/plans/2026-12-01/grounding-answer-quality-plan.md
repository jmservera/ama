---
description: Improve Employee evidence scope and measure six fresh answers
ms.date: 2026-12-01
---

# RPI Plan: Grounding Answer Quality

## Task Metadata

* Task ID and slug: `grounding-answer-quality`.
* Date: `2026-12-01`, inherited session date.
* Research: [.copilot-tracking/research/2026-12-01/grounding-answer-quality-research.md](../../research/2026-12-01/grounding-answer-quality-research.md).

## Executive Summary

Clarify generic Employee instructions for source scope, cited visibility,
material gaps and per-claim citation coverage, then capture six fresh nano
answers against the original questions/bundles and judge them with calibrated
v3. Keep source retrieval, specialist prompts, frozen approvals and safety
bars unchanged. The bounded experiment is measured: unchanged v3 still accepts
3/6, with the same three cases failing. Candidate `c92e09dbe` is independently
attested and published; Source projects CI 46768737071 is queued, not passed.
The disclosed pre-existing core mypy baseline remains. This bounded plan is
complete, but the broader quality outcome is not.

### What You May Not Know

The original six serving calls are spent. The owner separately authorized
six more; those are now spent. Eight judge runs remain from the ten-run
extension. One attempt per question, no retries. The 3/6 result is preserved,
not repaired by manually editing responses or repeating unchanged judging.

## Phase Checklist

### After

```mermaid
flowchart LR
  Prompt["Employee evidence instructions (P09)"]
  Context["Existing captured public sources and visibility"]
  Serving["Six fresh bounded answers (P10)"]
  Judge["Unchanged calibrated rubric v3"]
  Evidence["Registered quality report (P10)"]
  Prompt --> Serving
  Context --> Serving
  Serving --> Judge
  Judge --> Evidence
  classDef changed stroke-width:3px
  classDef new stroke-dasharray:6 4,stroke-width:2px
  class Prompt changed
  class Serving,Evidence new
```

<!-- rpi:phase id=P09 -->
### [x] P09: Clarify evidence responsibility

Goals:
* Employee answers distinguish reference, workflow and case scope, disclose
  missing records and cite the actual support for their claims.

Dependencies:
* Research F10-F12.

Changes in the map: Employee evidence instructions.

<!-- rpi:task id=P09-T01 -->
#### [x] P09-T01: Clarify and test generic Employee instructions

Goals:
* Models receive explicit scope, visibility and citation obligations without
  extra evidence access, hidden answer additions or altered specialist prompts.

Requirements:
* FR-301 and NFR-301.

Details:
* Limit production changes to Employee `SYSTEM` unless tests demonstrate a
  directly coupled need. Read/cite supplied visibility, reference status
  and material gaps; do not generalize a source to the whole bundle.
* Keep abstention, action/status/number checks, untrusted-source handling,
  limits and role/source-drift rechecks intact.
* The six fresh outputs exposed the same partial-source false positive in
  the passive form "the complete standard is not held in this source".
  Permit only that additional exact source-limitation construction under
  the existing actually-cited-partial condition. Keep affirmative, full,
  uncited and mixed case-completion/numeric controls rejected.
* Reuse the production input-composition test for case-free and case-visible
  paths; at most one new test method. Validate full composed input rather
  than testing a constant alone.
* Run existing chat panel/reference, agents chat-eval, held-out and tokenomics
  tests; lint/format and the project mypy commands. Preserve and disclose the
  known whole-core unused-ignore baseline if unchanged. Confirm dynamic
  Employee prompt binding changes while specialist freeze remains valid.
* Update directly related component documentation.

References:
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py).
* [src/core/tests/test_reference_grounding.py](../../../src/core/tests/test_reference_grounding.py).
* [src/agents/src/zava_forward/agents/chat_eval.py](../../../src/agents/src/zava_forward/agents/chat_eval.py).
* Research C15-C16.

Dependencies:
* None.

<!-- rpi:phase id=P10 -->
### [x] P10: Measure fresh answers and retain outcomes

Goals:
* Measure the changed Employee prompt against fixed questions, sources,
  model and evaluator without confusing fresh inference with replay.

Dependencies:
* P09.

Changes in the map: bounded fresh answers and registered quality report.

<!-- rpi:task id=P10-T01 -->
#### [x] P10-T01: Capture, judge and publish bounded evidence

Goals:
* Retain six genuine new outputs, exact inputs/usage and native v3 findings
  with all remaining limitations and adverse results.

Requirements:
* FR-302 and NFR-301.

Details:
* Reuse isolated synthetic case-free users and the original six questions,
  advisory lenses and captured reference bundles, including the upload
  quarantine. Do not feed expected answers or native judge reasons to serving.
* Use the same `standard` nano deployment. Reserve exclusive capture and
  prepared destinations before effect; persist each physical attempt before
  calling. At most six total new serving attempts, no SDK/application retry.
* Confirm no input privacy/contract violations or over-limit prompt. Keep
  prompt/context hashes and runtime source hashes. Stop uncertain/failed calls
  rather than silently refilling the sample.
* Preserve the original five answers/one withhold from fresh capture. After
  the measured passive-limitation correction, replay those six outputs
  offline with exact captured input equality; no more serving calls.
* Use unchanged calibrated evaluator version `3` for one run of at most six
  captured outputs, reserving receipt before access. Count it against the
  nine remaining judge runs; no blind create retry. No new calibration or
  repeated unchanged run is needed.
* Add [src/agents/evals/staff_grounding_answer_quality_v1.json](../../../src/agents/evals/staff_grounding_answer_quality_v1.json) only as a
  privacy-checked reporting projection; exact submitted context remains in
  Foundry. Preserve earlier 1/6, 2/6 and 3/6 assets unchanged.
* Register the new asset/provenance; update guide, dictionary, synthesis,
  index and append-only log. Run registry/runner/provenance tests, unchanged
  native JSON/CSV validator, added-link/JSON/whitespace checks.
* Obtain bounded independent publication assessment and exact-commit
  attestation, publish under retained owner authority and observe new-head CI.
  Do not restart the owner-stopped full local gate or merge the PR.

References:
* [src/agents/evals/staff_grounding_contract_reassessment_v1.json](../../../src/agents/evals/staff_grounding_contract_reassessment_v1.json).
* [src/agents/evals/run_staff_grounding.py](../../../src/agents/evals/run_staff_grounding.py).
* [src/agents/evals/staff-grounding-guide.md](../../../src/agents/evals/staff-grounding-guide.md).
* Research C14 and C17.

Dependencies:
* P09-T01.

## User Decisions and Requirements

The owner selected "Fix remaining answer-quality gaps first; authorize up to
six new serving-model calls and use the existing judge budget". Quality work
precedes the reader. Automatic agent-owned participation continues.
No new scope decision remains: D13-D16 select Employee-only generic prompts
and fixed-source/model/v3 comparison. A source/model/specialist change,
approval renewal or extra serving allowance would need separate direction.

## Planning Readiness and Next Step

Bounded implementation complete. Child critique and Review were skipped by
the inherited session rule, not passed. Independent publication assessment
and exact-commit attestation are complete for `c92e09dbe`; new-head CI remains
queued. Continue the newly authorized typed-evidence work in its own child,
retaining unresolved quality and CI/human gates.

## Goals and Scope

Correct the measured Employee evidence-use failures. Do not alter source
snapshots, retrieval profiles, specialist prompts, thresholds, human rights,
private datasets, deployment or reader UI.

## Functional Requirements

* FR-301: Generic Employee instructions require accurately scoped claims,
  cited visible/missing-record limits and complete citation coverage.
* FR-302: Six fresh bounded answers are assessed against fixed sources/model
  and calibrated v3, with input/runtime hashes and honest native outcomes.

## Non-Functional Requirements

* NFR-301: Preserve role/privacy/isolation, action/status/number safeguards,
  approval boundaries, source drift checks, finite attempt budgets and prior
  evidence. No expected-answer injection or post-check answer laundering.

## Risks and Open Questions

Native judging can vary and six easy Employee questions do not establish
specialist/adversarial or legal acceptance. Prompt changes may not fix every answer. P10-T01 stops paid serving after
six attempts even if failures remain. That allowance is now spent; the
passive-limitation correction permits only offline replay before judging.
If P09-T01 affects frozen specialist approvals, stop that change rather than
silently re-signing them. SDK deprecation and Unknown pricing remain disclosed.
Prior-head CI does not validate this new prompt.

## Sources

Research F10-F12 and the explicit owner correction request are the business
basis. A quick chat-PRD filename search found no supplied task-specific PRD;
this is not a BRD/PRD/ADR amendment or a new autonomy requirement.

## Critique Disposition

Skipped by child-loop default; no new critique requested.

## Artifact Self-Check

Tests belong in existing core reference/chat and agents chat-policy tests.
Maximum new test methods: one. Removals: none. Canonical 30-case corpus,
CSV, v3 rubric, historical receipts and frozen approval bodies are immutable
for this iteration. Only the new quality reporting projection is generated.

## Follow-Up Items

* Reference reader remains queued under the original grounding/publication
  dependency and the owner's explicit quality-first choice.
* Wider specialist, hard/adversarial and expert acceptance remain separate.
* SG-002/004/005 still fail after generic instructions. A typed evidence-scope,
  missing-evidence and handoff contract is an unvalidated follow-up proposal.
  New serving authority is required before further inference; eight remaining
  judge runs cannot regenerate answers.

## Handoff

Implementation owns
`.copilot-tracking/changes/2026-12-01/grounding-answer-quality-changes.md`.
