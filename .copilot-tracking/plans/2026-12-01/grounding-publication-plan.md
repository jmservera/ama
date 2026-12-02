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
corrections to the existing PR using the owner's latest CI/CD direction.
The reference reader remains a separate, owner-selected follow-up after push.

### What You May Not Know

The owner independently committed and pushed the original implementation at
`033598888` and opened PR 2682. This does not establish correction acceptance
or a passing full external gate. Python 3.12 and scanner prerequisites have
been restored in private task directories; the gate must select that PATH.

## Phase Checklist

P04 changes the existing public-fixture provenance gate and publication evidence.
Application connections remain unchanged. The gate registers native-format
fixtures and reads their nested synthetic marker without excluding payloads
from recursive privacy scans.

<!-- rpi:phase id=P04 -->
### [ ] P04: Complete bounded coverage and publication

Goals:
* Establish a truthful publication decision without repeating the broad review.

Dependencies:
* Completed P03 local corrections and owner canvas selection FB-002.

Changes in the map: public-fixture provenance gate and publication evidence.

<!-- rpi:task id=P04-T01 -->
#### [x] P04-T01: Finalize coupled CI corrections and named independent coverage

Goals:
* Assess worker snapshot consumption, release binding and no-case profile
  boundaries, plus the two corrected behaviours and finalized CI corrections.

Requirements:
* FR-008, FR-010, NFR-005.

Details:
* Reuse the same reviewer for those five boundaries only, with a maximum of
  12 calls or five elapsed minutes. Preserve partial/unread coverage explicitly.
* Append evidence and decisions to the original review; never replace the
  original Partial/Defects found assessment.
* Preserve the synthetic browser axe output in the repository with its limits.
* The earlier bounded result is Partial and has been consumed. Complete only
  the remaining release callee, worker prefix, provenance/version handling
  and authorized renewal at the finalized candidate. Do not restart the broad
  review or re-poll the idle reviewer.
* Hosted failures identify missing evaluation/provenance registrations.
  Preserve the native dataset schema and all prior calibration outcomes.
  Support nested metadata markers without suppressing recursive scans;
  retain existing registry coverage and version checks. At most one focused
  provenance mutation test is added.
* Preserve a retrievable historical held-out manifest, original approval and
  pinned digest. The owner-authorized canonical renewal reuses all 16 cases,
  expected outcomes and thresholds, pins the five approved prompt changes,
  and records only the owner's synthetic-only authorization. Never sign
  dynamically or copy the historical approval as approval of the replacement.
* Add at most two focused renewal regressions in the existing held-out test
  file. Run held-out, tokenomics and held-out API selectors; retain tampering,
  independence, live-mode and prompt-isolation checks. No test removals.
  Existing dispatch/release and P03 regressions remain the other owners.
  These are regression checks, not serving-model quality evals.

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
* The owner explicitly stopped the full local gate on 2026-12-01 and directed
  reliance on CI/CD for this work. Do not restart it or claim a full receipt.
  Retain targeted local checks, independent source assessment and exact-head
  hosted CI results; unresolved required findings still block acceptance.
* Observe independent exact-head assessment and hosted CI for the new head.
  Gate evidence cannot be reused after source, base, tool or input changes.
* Push is authorized by the owner request; merge and deployment are not.
  No new paid run is needed for local path/budget corrections.
* Source and regression corrections belong to P04-T01 so independent coverage
  assesses the finalized implementation before this publication task.
  Generated browser evidence is copied, not manually edited.
* Preserve the completed owner-authorized main merge and the adverse admission
  evidence. No rebase, force-push or ignored-file cleanup is authorized.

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
* Owner-authorized decision for P04-T02, recorded 2026-12-01T19:31:53Z:
  [.copilot-tracking/reviews/logs/2026-12-01/grounding-freeze-renewal-proposal.json](../../reviews/logs/2026-12-01/grounding-freeze-renewal-proposal.json)
  records: "Approve the new synthetic-only freeze with unchanged cases and
  thresholds; preserve the historical freeze". No old approval may be copied
  to the replacement; no new expert labelling or operational clearance is
  implied.
* Owner authorized merging latest `origin/main` into the existing topic and
  continuing validation. Response recorded 2026-12-01T21:19:01Z, with fetched
  main `b6ffd4e9a`. Preserve commits and existing ignored files; no rebase,
  force-push or PR merge into main. The earlier ancestry rejection is retained.
* Latest owner direction: "stop the full gate, we don't need it now, we can
  rely on the CI/CD". This is a task-specific validation change, not a passing
  gate or a repository-wide policy change.

## Planning Readiness and Next Step

P04-T01 is complete. The authorized main merge and merged regressions are
complete. Exact-head attestation at `a39e1d241` found no material merge defect.
The local gate was interrupted at owner direction. All 31 hosted checks
succeeded at published `f615fe559`. P04-T02 remains open for later evidence
publication and applicable current-head review; old-head success does not
cover new commits.

## Functional Requirements

* FR-008: independently cover the named outstanding contracts and corrections.
* FR-009: retain evidence and satisfy exact-head/full-tier publication checks.
* FR-010: renew only the authorized synthetic freeze; preserve the historical
  manifest, approval, cases and thresholds and retain all drift/live guards.

## Non-Functional Requirements

* NFR-005: preserve source permissions, original assessments, finite paid
  authority, explicit failures, human approval and the no-merge boundary.

## Risks

* P04-T02: private Python 3.12, actionlint, ShellCheck and Trivy are available.
  Docker is responsive. Use the private tool PATH without weakening the gate.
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
