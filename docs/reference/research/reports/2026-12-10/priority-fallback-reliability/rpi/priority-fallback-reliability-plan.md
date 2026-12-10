<!-- markdownlint-disable-file -->
# RPI Plan: Priority fallback reliability

## Task Metadata

* Task ID: priority-fallback-reliability
* Task slug: priority-fallback-reliability
* Plan date: 2026-12-10
* Decision participation: agent-owned; automatic child of the latency task.

## Executive Summary

Correct the reproduced false rejection of resolving priority citation metadata
without relaxing actual-value or explanation privacy checks. Add only a bounded
failure-part diagnostic and focused regression coverage. Keep the fix local.

### What You May Not Know

This cannot establish the exact historical phrase that was withheld. It fixes a
proven defect and makes future failures distinguishable without recording text.

## Phase Checklist

P03 changes the existing priority validator/view in `Store` and the citation
helper in `ai_tasks`; their connections and the privacy projection stay intact.

<!-- rpi:phase id=P03 -->
### [x] P03: Correct priority citation screening

Goals: Valid public citation metadata does not cause a rules fallback, and
actual private content continues to be rejected or withheld.

<!-- rpi:task id=P03-T01 -->
#### [x] P03-T01: Fix metadata screening and failure detail

Goals: Apply the same bounded citation-content rule in validation and rendering.

Requirements: FR-002, FR-003, NFR-003, NFR-004; PRD-2026-AMA48-001 PR-007 in
[docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../../../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md)
(in-review, unsigned; advisory-only product direction unchanged).

Details: Add at most four focused regression tests in the existing priority
validation test module. Prove metadata collision before correction; protect
values in resolving citations and reasons, unknown/dynamic prefixes, and fresh
post-model visibility. Re-project the stored workflow comparison's text too:
the role-refresh regression exposed a raw comparison citation bypassing the
existing item filter. Reuse per-case screening only inside this one render
to avoid duplicate scans when projecting the comparison. Remove nothing. Canonical targets are existing core
source, tests and core README; no generated source or web changes.

References: [src/core/src/zava_forward/core/store.py](../../../../../../../src/core/src/zava_forward/core/store.py),
[src/core/src/zava_forward/core/ai_tasks.py](../../../../../../../src/core/src/zava_forward/core/ai_tasks.py),
[src/core/tests/test_priority_validation_failure.py](../../../../../../../src/core/tests/test_priority_validation_failure.py),
[research](./priority-fallback-reliability-research.md).

Dependencies: none.

<!-- rpi:task id=P03-T02 -->
#### [x] P03-T02: Validate and retain local evidence

Goals: Demonstrate the correction and preserved guard behavior without publishing.

Requirements: FR-003, NFR-003, NFR-004.

Details: Run the priority validation, priority ordering, data protection,
withheld-overfire, ranking, telemetry and diagnostics suites together. Run
core Ruff, changed-test formatting, bare core mypy and whitespace checks.
Do not treat the known baseline mypy failure as a new pass. Run no full gate.
Retain original evidence and changed-file hashes, not private matched values.

References: [src/core/pyproject.toml](../../../../../../../src/core/pyproject.toml),
[src/core/README.md](../../../../../../../src/core/README.md).

Dependencies: P03-T01.

Dependencies: completed C4-C6 research and owner request.

Changes in the map: `Store` validation/view and `ai_tasks` citation content.

## User Decisions and Requirements

* Owner: investigate intermittent fallback and fix it.
* Preserve the current branch and all existing unrelated edits; no move, stash,
  commit, Git push, PR or new cloud deployment in this local follow-up.
* D3: select resolving static-label metadata handling, not a global phrase
  exception, skipped guard, retry or model change.

## Planning Readiness and Next Step

Planning complete, Ready for implementation. No unresolved local-scope decision.

## Functional Requirements

* FR-002: Only currently resolving static citation metadata may be omitted from
  value screening. Keep actual values, reasons and unknown/dynamic labels screened.
* FR-003: Preserve case scopes, citations, ranking, provenance, source validation,
  model gates, post-model refresh and human approval.

## Non-Functional Requirements

* NFR-003: Failures identify reason versus citation without private values or
  model text; existing meter and assistant event shapes remain untouched.
* NFR-004: Local tests only; publication is outside scope. Classification:
  privacy-sensitive behavior correction, full tier for any later ordinary
  deployment/publication; this targeted local run is not a full receipt.

## Risks and Open Questions

An unrecognized or stale source label must retain full-string screening. An
authorized label's value can still be prohibited. Legitimate privacy rejection
must remain possible; no promised live success percentage follows from fixtures.

## Critique Disposition

Skipped by the automatic parent's child-task default. Not a Pass.

## Follow-Up Items

After local validation, owner can review the candidate and explicitly authorize
the next demo test/deployment subject to the applicable approval and checks.
