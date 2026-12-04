---
description: Standard critique of the agent reference grounding plan
ms.date: 2026-12-01
---

# RPI Plan Critique: Agent reference grounding

* Task: agent-reference-grounding.
* Depth: standard, first-task default.
* Type: initial.
* Critique execution: Complete.
* Verdict: Revise.
* Boundary: supplied plan and its research; no additional research.
* Method: direct sequential assessment. Evidence fits the primary context;
  no lens subagent is needed under host review constraints.

## Lens Assessments

| Lens | Scope | Effort and source | Status |
| --- | --- | --- | --- |
| Evidence and authority | FR-001/002/003, P01 | auto, direct assessment | complete |
| Execution and validation | FR-004/005, P02 | auto, direct assessment | complete |

## Findings

### PC-001: Reference presence alone does not establish current legal authority

* Severity: Medium.
* Related IDs: FR-002, P01-T01, P01-T02.
* Evidence: LawStore seeds are not_reviewed; plan permits them as reference
  copies but does not state how that distinction survives the visible answer.
* Impact: a model could cite a reference-only excerpt without its limitations.
* Smallest useful change: require reference-backed outputs to retain a visible
  reference-only/human-review notice and source metadata, and test that reference
  citations cannot establish a case fact or approval.
* Owner: planner; direct correction.
* Resolving evidence: plan requirement plus composition/output tests.

### PC-002: New reference versions need a completion-time comparison

* Severity: Medium.
* Related IDs: NFR-002, P01-T02.
* Evidence: specialist source signatures and chat publication checks already
  compare source state; external reference context must participate in both.
* Impact: a response could use reference content that changed during inference.
* Smallest useful change: include references in specialist snapshot signatures
  and recompute the bounded chat reference context before publishing; test a
  mid-call source mutation.
* Owner: planner; direct correction.
* Resolving evidence: explicit task condition and a failing-on-drift test.

## Coverage and Limitations

All four tasks, phase dependencies, functional requirements, privacy constraints,
test ownership and hosted gating were assessed. No Critical or High finding.
The native rubric API is evidenced; hosted judge compatibility remains an explicit
validation uncertainty, not a critique blocker. No collector repair is justified.

## Next Action

Planner applies PC-001 and PC-002. No user decision is required.
