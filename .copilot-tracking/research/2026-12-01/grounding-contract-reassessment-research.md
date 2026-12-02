---
description: Bounded correction of measured citation and reference-limit contracts
ms.date: 2026-12-01
---

# Task Research: Grounding contract reassessment

## Executive Summary

The six-response pilot supplies exact reproductions for three contract
defects: an unprefixed provision ID is rejected, a partial-reference caveat
is treated as an unsupported completion claim, and the rubric mistakes
bundle metadata for a provision. Correct these boundaries without changing
model prompts, source snapshots, thresholds or approval rights.

Research is complete for the measured failures. Existing evidence is reused;
the dependent development evaluator must fingerprint the changed guard policy.

## What You May Not Know

Replaying the original six model outputs through the corrected application
can measure these deterministic corrections without new serving calls.
A new rubric version needs positive and adverse typed-citation controls
before its replay results can be interpreted. Such results are not fresh
model inference and are not directly comparable model-quality scores.

## Findings

### F7: Canonicalize only supplied public-reference aliases

`parse_reply` keeps exact allowlisted keys. Public provision metadata shows
the same ID without the outer `reference/` namespace. A bounded compatibility
mapping can publish the canonical key without adding an unseen source.
Case IDs, workflow IDs and the reserved bundle-status key must not gain
new aliases.

* Evidence-backed finding; C10. Confidence: exact parser and adapter code.

### F8: A document limitation is not a case-completion assertion

The lexical guard sees `complete` in the observed negative caveat. A narrow
exception must require an actually cited partial reference and apply only
to the document-limitation phrase. Other completion assertions, statuses
and numbers must remain checked.

* Evidence-backed finding; C11. Confidence: preserved response and guard code.

### F9: Typed citations need distinct evidence scopes

`reference/status` cites the supplied bundle notice, not law. A workflow
key cites the supplied workflow text, not a public provision. Both require
exact supplied identities and must fail if used to establish legislation,
case consent, awards or approval. Provision version/hash checks remain.

* Evidence-backed finding; C12. Confidence: adapter contract and native
  SG-006 failure reason.

## Recommendation and Alternatives

Select exact allowlist-based alias canonicalization, a metadata-gated
negative completeness exception and a versioned typed-citation rubric.
Reject broad fuzzy ID matching, removal of the status guard and manual
score correction. Defer prompt, retrieval and model changes.

## Scope and Questions

This convergence research prepares the contract-correction plan for the
existing automatic session. No private data, live app state, deployment,
reader UI or fresh serving inference is in this bounded correction.

* Q9: Can normalization preserve the existing source boundary? C10.
* Q10: Can the caveat pass without admitting completion claims? C11.
* Q11: Can typed citation controls retain rejection of fabricated or
  overextended evidence? C12; calibration will test the revised judge.

## Decisions and Feedback

Numbering continues the preceding pilot research's F4-F6, Q6-Q8, C6-C9,
W7 and D6-D8.

| Group | Decision or feedback item | Status | Owner and basis |
| --- | --- | --- | --- |
| D9 | Fix contracts and reassess | Confirmed | Owner request 2026-12-01 |
| D10 | Replay saved outputs before any new serving inference | Selected | Agent; isolate deterministic effects and preserve finite budget |
| D11 | At most two remaining judge runs: calibration then replay | Selected | Existing three-run allowance, one already spent |
| D12 | No new broad RPI critique/Review | Skipped | Child default; independent publication review remains required |

## Risks and Open Questions

Calibration can fail; then do not grade the replay with an unvalidated rubric.
Source/prompt identity must match the captured inputs before replay can be
treated as a controlled contract comparison. Missing-evidence and retrieval
quality findings remain separate.

## Planning Readiness and Next Step

Research disposition: executed. Planning Readiness: Ready. The development
evaluator fingerprints the status regex and a policy description; update
that binding for the new citation and partial-reference rules. Existing
tests provide the source-drift, role, numeric and action denial regressions.
Automatic, agent-owned decisions apply. No new serving call is authorized;
no threshold or historical result can be rewritten.

## Research Record

### Method and Boundaries

Root `.copilot-tracking/research`, date from the existing 2026-12-01 session.
Primary path is this file. Focused posture is selected because named defects
and exact observed outputs define the boundary. Applicable repository
privacy, provenance, testing and gate-stop instructions apply.
`evaluation-design` supplies evaluation-contract guidance. No new catalog
research is needed for the already-used native interface.

### Research Cycle Log

* Wider: reused the pilot's six native item reasons and checked the parser,
  source adapter and seven-dimension rubric.
* Deeper: traced output checks and existing chat/evaluation regressions.
* Contrarian: retain invented/inaccessible citation denial, source drift,
  affirmative completion and numeric checks; add adverse citation controls.
* Synthesis: `agents.chat_eval.bindings` owns the development policy hash.
  Add the new limitation pattern and explicit citation-policy revision;
  leave historical receipts and held-out approvals unchanged.
* Re-entry: not needed; native calibration is an implementation check,
  not authority to expand the budget or repeat failed creates.

### Evidence Log

| ID | Claim or finding |
| --- | --- |
| C10 | [chat parser](../../../src/core/src/zava_forward/core/chat_panel.py), `parse_reply`; [reference adapter](../../../src/core/src/zava_forward/core/reference_grounding.py), `citation_sources` |
| C11 | [native pilot](../../../src/agents/evals/staff_grounding_model_pilot_v1.json), SG-003; [output guard](../../../src/core/src/zava_forward/core/chat_panel.py), `unsupported_claims` |
| C12 | [rubric](../../../src/agents/evals/staff_grounding_rubric.json), `citation_fidelity`; native pilot SG-006 |
| C13 | [development evaluator](../../../src/agents/src/zava_forward/agents/chat_eval.py), `bindings`; [reference tests](../../../src/core/tests/test_reference_grounding.py) |

### Self-Check

No human or legal approval, paid inference, source changes or optional
cleanup was performed during research. Existing adverse outcomes are retained.
