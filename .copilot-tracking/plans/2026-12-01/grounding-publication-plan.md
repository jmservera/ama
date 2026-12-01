---
description: Owner-selected bounded independent coverage and grounding publication gates
ms.date: 2026-12-01
---

# RPI Plan: Grounding publication

## Task Metadata

* Task: `grounding-publication`, selected child of `agent-reference-grounding`.
* Scope: P04 only; original research and Review are retained.

## Executive Summary

Complete only the named missing independent coverage and assess the two locally
corrected defects. Preserve original outcomes and validation evidence. Publish
corrections to the existing PR only after the required full-tier gates pass.
The reference reader remains a separate, owner-selected follow-up after push.

### What You May Not Know

The owner independently committed and pushed the original implementation at
`033598888` and opened PR 2682. This does not establish correction acceptance
or a passing full external gate. Python 3.12 and scanner prerequisites are not
currently on PATH.

## Phase Checklist

P04 retains the application connections and corrected behaviours. Hosted CI
also requires registering the native-format fixtures and reading their nested
synthetic marker without excluding any payload from privacy scans.

### After

```mermaid
flowchart LR
  V["Public-payload checker (P04)"] --> R["Fixture registries (P04)"]
  V --> D["Native evaluation fixtures (P04 labels only)"]
  P["Publication decision (P04)"] --> E["Validation evidence (P04)"]
  style V stroke-width:3px
  style R stroke-width:3px
  style D stroke-width:3px
  style P stroke-width:3px
  style E stroke-width:3px
```

<!-- rpi:phase id=P04 -->
### [ ] P04: Complete bounded coverage and publication

Goals:
* Establish a truthful publication decision without repeating the broad review.

Dependencies:
* Completed P03 local corrections and owner canvas selection FB-002.

Changes in the map: public-payload checker, fixture registries, explicit fixture
labels, validation evidence and publication decision.

<!-- rpi:task id=P04-T01 -->
#### [ ] P04-T01: Complete named independent source coverage

Goals:
* Assess worker snapshot consumption, release binding and no-case profile
  boundaries, plus the two corrected behaviours.

Requirements:
* FR-008, NFR-005.

Details:
* Reuse the same reviewer for those five boundaries only, with a maximum of
  12 calls or five elapsed minutes. Preserve partial/unread coverage explicitly.
* Append evidence and decisions to the original review; never replace the
  original Partial/Defects found assessment.
* Preserve the synthetic browser axe output in the repository with its limits.
* No test removals or additions; use P03 regressions and existing dispatch and
  release coverage. These are regression checks, not serving-model quality evals.

References:
* [.copilot-tracking/reviews/logs/2026-12-01/agent-reference-grounding-review.md](../../reviews/logs/2026-12-01/agent-reference-grounding-review.md).
* [.copilot-tracking/changes/2026-12-01/grounding-corrections-changes.md](../../changes/2026-12-01/grounding-corrections-changes.md).

Dependencies:
* None.

<!-- rpi:task id=P04-T02 -->
#### [ ] P04-T02: Validate the finalized candidate before correction publication

Goals:
* Publish only a candidate meeting the repository's full-tier requirements.

Requirements:
* FR-009, NFR-005.

Details:
* Commit task-owned corrections and original evidence with the authenticated
  privacy-safe email and required coauthor; do not amend owner commits.
* Fetch main and run the complete local gate with a new short external output
  path. Verify the receipt against current main immediately before publication.
  A missing prerequisite, failed receipt or unresolved material finding blocks
  push; no partial receipt, weakened check or cloud fallback substitutes.
* Observe independent exact-head assessment and hosted CI for the new head.
  Gate evidence cannot be reused after source, base, tool or input changes.
* Push is authorized by the owner request; merge and deployment are not.
  No new paid run is needed for local path/budget corrections.
* Canonical source/test files remain unchanged in this task unless the limited
  comparison or exact-head hosted failures identify a required defect.
  Generated browser evidence is copied, not manually edited.
* Hosted failures at the original head identify missing evaluation/provenance
  registrations. Preserve the canonical native dataset schema and all prior
  calibration outcomes. Support nested metadata markers without suppressing
  recursive privacy scans; add at most one focused mutation test for that
  format extension. Retain all existing registry coverage and version checks.
* The old held-out freeze correctly rejects the five changed staff prompt
  fingerprints. Preserve its human approvals and frozen hashes. A new approved
  freeze is a human decision, not an automatic digest refresh or paid-judge
  substitute; pause publication until resolved.

References:
* [src/README.md](../../../src/README.md).
* [.copilot-tracking/rpi-sessions/2026-12-01/agent-reference-grounding/agent-reference-grounding-state.json](../../rpi-sessions/2026-12-01/agent-reference-grounding/agent-reference-grounding-state.json).

Dependencies:
* P04-T01.

## User Decisions and Requirements

* Owner selected FU-1 then FU-2; corrections are locally validated.
* Automatic progression and agent-owned decisions remain.
* Up to three new paid eval runs are authorized if needed; none is required
  or selected by this publication plan.
* Implement the attached saved-document reader only after grounding is finished
  and pushed. Do not mix it into this correction scope.
* Pending human decision for P04-T02:
  [.copilot-tracking/reviews/logs/2026-12-01/grounding-freeze-renewal-proposal.json](../../reviews/logs/2026-12-01/grounding-freeze-renewal-proposal.json)
  proposes a new synthetic-only freeze with the same 16 cases and thresholds.
  Approval fields are null. No old approval may be copied to the replacement.

## Planning Readiness and Next Step

Ready for bounded coverage and prerequisite assessment, not for publication.
Original research is reused. Missing local gate tools are a publication risk,
not permission to change shared tools or bypass a gate.

## Functional Requirements

* FR-008: independently cover the named outstanding contracts and corrections.
* FR-009: retain evidence and satisfy exact-head/full-tier publication checks.

## Non-Functional Requirements

* NFR-005: preserve source permissions, original assessments, finite paid
  authority, explicit failures, human approval and the no-merge boundary.

## Risks

* P04-T02: Python 3.12, actionlint, ShellCheck and Trivy are not found on PATH
  or in the bounded alternate-tool search. Docker is responsive. Missing tools
  must be resolved without weakening or misrepresenting the gate.
* P04-T02: core mypy has a recorded unrelated baseline unused-ignore failure.
  Do not fix it silently or claim that a failing full gate passes.
* P04-T02: the original PR has four failed hosted jobs. Missing registrations
  can be repaired locally; stale human-authorized held-out evidence cannot be
  silently resigned by an agent.

## Critique Disposition

Skipped by the automatic parent's child-loop default. No new architecture or
business-source requirement changes. No further broad RPI Review is started.

## Follow-Up Items

The owner-selected whole-saved-reference reader follows grounding completion
and push. Its design remains in the supplied UX artifact; this plan does not
claim UI implementation, accessibility acceptance or legal verification.

## Handoff

Changes record:
`.copilot-tracking/changes/2026-12-01/grounding-publication-changes.md`.
