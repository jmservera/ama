---
description: Limited independent coverage and full-tier publication evidence
ms.date: 2026-12-01
---

# RPI Changes: Grounding publication

## Scope and Status

P04 only. The original implementation was committed and pushed by the owner at
`033598888` in PR 2682. FU-1 corrections pass targeted local checks; publication
still requires the full external gate and exact-head assessment.

## Plan

[.copilot-tracking/plans/2026-12-01/grounding-publication-plan.md](../../plans/2026-12-01/grounding-publication-plan.md)

## Completed Work

The following records completed portions of P04. Both full task markers remain
open for the explicitly named independent and publication requirements.

### P04-T01: Bounded independent coverage and retained evidence

The same reviewer has only the worker snapshot, release binding, no-case profile
boundary and two corrected paths to assess, with a 12-call/five-minute bound.
No new broad Review is requested.

The returned follow-up is Partial. It confirms both corrections and no-case
and caller-side boundaries, but leaves the release callee, worker prefix and
new provenance changes for the final exact-head assessment. Original Review
outcomes remain unchanged; parent source traces are not labelled independent.

The generated browser axe result is preserved in
[.copilot-tracking/reviews/logs/2026-12-01/agent-reference-grounding-browser.json](../../reviews/logs/2026-12-01/agent-reference-grounding-browser.json).
It records zero violations and 20 passing rules in each of three synthetic
states. It is not whole-application accessibility acceptance or serving-model
quality evidence. Existing native calibration receipts remain unchanged.

### P04-T02: Publication prerequisites

Docker 29.9.3 responds. Missing tools were restored into task-private prefixes:
Python 3.12.16, checksum-pinned actionlint 1.7.7, official-package ShellCheck
0.11.0 and digest-verified Trivy 0.76.0. An initial venv attempt lacked ensurepip;
the isolated installer then reused existing HTTP dependencies. No global
package, daemon permission or security control was changed.

The original exact-head hosted run 46701182013 has four failing jobs. Its
evaluation/public-payload registration failures are corrected: native metadata
versions and receipt schema versions remain checked; the native dataset's
nested synthetic marker is supported; all scalar privacy scans remain active.
Only explicit synthetic labels were added to earlier receipts. Original
identifiers, inputs, counts and outcomes remain unchanged.

The remaining held-out/API/tokenomics failures stem from the old human-authorized
freeze correctly refusing five changed staff prompt fingerprints. No hashes,
approvers, dates, thresholds or approval signatures were refreshed. A new
approved freeze is required before publication; paid judging cannot supply
human authorization. The full gate is not yet run at a finalized candidate,
and no passing receipt is claimed.

## Validation

* FU-1: core grounding 12, core chat/routing/contracts 98 and agents runner
  eight tests pass. API chat/gap-check: 94 pass with one opt-in browser skip.
* Final correction lint, formatting and whitespace checks pass across all
  five changed Python files.
* Core bare mypy retains the one recorded unrelated unused-ignore. Agents
  bare mypy passes. No new paid run has been used.
* Public provenance, form-review and phase-traceability: 34 tests pass,
  including the new missing/malformed nested-marker and retained-content-scan
  mutation. Evaluation registry/native runner: 16 tests pass.
* Lint for the CI repairs passes. New test regions were formatted without
  reformatting unrelated legacy test bodies.

## Plan Updates

Exact-head hosted evidence exposed directly coupled registration gaps and
intentional held-out prompt-version drift. P04-T02 now records the format
support, one bounded mutation test and the human-owned freeze decision.
Original approval records remain intact. This is still full tier; neither a
test exemption nor a paid evaluator can substitute for the missing approval.
The renewal proposal records all five old/current prompt fingerprints, the
unchanged 16 case IDs and unchanged thresholds; its approval fields are null.
It is a proposal, not new frozen evidence or authorization.

## Business Alignment

* None. No business-source requirement or operating control changes.

## Remaining Work and Follow-Ups

* Finish the named independent comparison and full-tier publication checks.
* Preserve original Partial/Defects found assessment and append follow-up
  evidence rather than rewriting the original findings.
* The owner-selected saved-reference reader waits for grounding completion
  and push. No UI implementation, merge or deployment occurred.
