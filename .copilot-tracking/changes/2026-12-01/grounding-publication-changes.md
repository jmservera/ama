---
description: Limited independent coverage and full-tier publication evidence
ms.date: 2026-12-01
---

# RPI Changes: Grounding publication

## Scope and Status

Latest direction: the owner stopped the full local gate and chose CI/CD for
this work. The process was already stopped by turn abort when explicitly
checked. Its incomplete external evidence is retained without claiming a pass.
The owner's concurrent `f615fe559` demo-scale change is committed and pushed;
it has not been reverted or amended.

P04 only. The original implementation was committed and pushed by the owner at
`033598888` in PR 2682. FU-1 corrections pass targeted local checks; publication
still requires the full external gate and exact-head assessment.
Read-only remote inspection now also shows `da66fab9e` on the topic branch.
This session issued no push for those corrections; their remote presence does
not establish that the remaining gates passed.

## Plan

[.copilot-tracking/plans/2026-12-01/grounding-publication-plan.md](../../plans/2026-12-01/grounding-publication-plan.md)

## Completed Work

P04-T01 is complete for its named boundaries and corrections. P04-T02 remains
open for current-head independent review and publication requirements.
All 31 hosted checks passed at `f615fe559`; they do not cover later evidence.
The local full gate is stopped under the owner's task-specific direction.

### P04-T01: Bounded independent coverage and retained evidence

The same reviewer has only the worker snapshot, release binding, no-case profile
boundary and two corrected paths to assess, with a 12-call/five-minute bound.
No new broad Review is requested.

The returned follow-up is Partial. It confirms both corrections and no-case
and caller-side boundaries, but leaves the release callee, worker prefix and
new provenance changes for the final exact-head assessment. Original Review
outcomes remain unchanged; parent source traces are not labelled independent.

The narrower independent completion assessed `02c8c7199` within 12 calls and
covered all four remaining boundaries without additional material findings.
It independently verified historical-manifest equality, both pinned digests,
unchanged cases/thresholds, current/historical drift behaviour, live-mode and
isolation guards, privacy scans and exact registry/version coverage. The
original Review now records RD-011/012 and this bounded scope. Its original
Partial/Defects found outcome is not overwritten.

The generated browser axe result is preserved in
[.copilot-tracking/reviews/logs/2026-12-01/agent-reference-grounding-browser.json](../../reviews/logs/2026-12-01/agent-reference-grounding-browser.json).
It records zero violations and 20 passing rules in each of three synthetic
states. It is not whole-application accessibility acceptance or serving-model
quality evidence. Existing native calibration receipts remain unchanged.

### P04-T02: Publication prerequisites

The owner-authorized merge of main `b6ffd4e9a` completed without conflicts in
`1d92b2a3b`. The merge used `--no-overwrite-ignore`; no existing ignored file,
published commit or main-branch history was removed or rewritten. The candidate
now descends from the reviewed main. The automatic chat merge is covered by
the merged regression selectors and awaits final exact-head attestation.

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

The held-out/API/tokenomics failures came from the old freeze correctly refusing
five changed staff prompt fingerprints. After explicit owner authorization,
`canonical_heldout_manifest()` now returns the separately pinned synthetic-only
renewal. `historical_heldout_manifest()` preserves the complete original body
digest and approval; its old versions still fail the drift guard. All 16 case
definitions, expected outcomes and thresholds are unchanged. No new expert
labelling or live clearance is claimed. The full gate is not yet run at a
finalized candidate, and no passing receipt is claimed.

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
* Renewal: 42 held-out, tokenomics and held-out API tests pass, including both
  added preservation/drift regressions. Lint and formatting pass for both
  modified Python files. Core bare mypy still reports only the known unrelated
  unused-ignore at `synthetic/device_provision.py`.
* Full-gate admission at `7f4fa6fea`, reviewed main
  `837b98de4dd706c1d1d33ae5c403258dce902a25`: blocked before selected checks.
  The original checkout contains existing ignored inputs. Those files were
  neither moved nor removed; a clean detached validation worktree at the exact
  candidate was created externally. Its unchanged full-gate invocation then
  stopped with "Candidate does not descend from the reviewed main base".
  No full suite or passing receipt exists. Merge-main authorization is required
  before a new candidate can enter this gate.
* After the approved merge: 114 core chat/priority/held-out/tokenomics tests
  pass, all 12 reference-grounding tests pass, and the API chat/held-out/gap-check
  selector runs 101 tests with one opt-in browser skip and no failures.
  An earlier API invocation named a nonexistent `test_gap_check_otel` module;
  that invocation failed with an import error. The corrected existing
  `test_gap_check` selector produced the recorded 101-test result.

## Plan Updates

Exact-head hosted evidence exposed directly coupled registration gaps and
intentional held-out prompt-version drift. P04-T02 now records the format
support, one bounded mutation test and the human-owned freeze decision.
Original approval records remain intact. This is still full tier; neither a
test exemption nor a paid evaluator can substitute for the missing approval.
The renewal proposal records all five old/current prompt fingerprints and the
unchanged 16 case IDs and thresholds. The owner explicitly authorized that
synthetic-only renewal in the question form; the response and recording time
2026-12-01T19:31:53Z are now retained in the decision packet and both task states.
Implementation will preserve the historical manifest and approval, with a
separately pinned replacement rather than dynamic signing. No new expert
labelling or operational clearance is claimed.
Coupled CI corrections and the renewal are now assigned to P04-T01, before its
final independent assessment; P04-T02 consumes that finalized candidate for the
full gate and publication. This removes the prior circular readiness ordering
without changing scope or approval boundaries.

## Business Alignment

* None. No business-source requirement or operating control changes.

## Remaining Work and Follow-Ups

* Observe CI/CD at any later published head; all 31 checks succeeded at
  `f615fe559`. Do not restart the local full gate.
* Independent source comparison and the authorized main merge are complete.
  Final merged-source attestation at `a39e1d241` found no material merge
  defect. Retain the earlier blocked/interrupted gate evidence, not a pass.
  Subsequent owner and pilot-evidence changes are outside that attestation.
* Preserve original Partial/Defects found assessment and append follow-up
  evidence rather than rewriting the original findings.
* The owner-selected saved-reference reader waits for grounding completion
  and push. No UI implementation, merge or deployment occurred.
* The requested actual-model evaluation and improvement analysis are complete:
  one of six easy Employee responses passed unchanged v2; five failed,
  none errored. The earlier 50 percent was a mixed scripted-control score.
  New evidence is validated but not independently reviewed; proposed fixes
  are not implemented. See the
  [.copilot-tracking/changes/2026-12-01/grounding-quality-eval-changes.md](grounding-quality-eval-changes.md).
