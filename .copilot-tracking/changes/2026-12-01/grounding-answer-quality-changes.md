---
description: Employee evidence-scope instructions and fresh-output measurement
ms.date: 2026-12-01
---

# RPI Changes: Grounding Answer Quality

## Metadata

* Task: `grounding-answer-quality`.
* Plan: [.copilot-tracking/plans/2026-12-01/grounding-answer-quality-plan.md](../../plans/2026-12-01/grounding-answer-quality-plan.md).

## Scope and Status

P09 is complete; P10-T01 is active. Employee-only instructions now distinguish
source scopes, require cited visibility/material gaps and distinct support
for claims. Shared specialist/frozen contracts remain intact. No new serving
or judge call yet.

## Planned Validation

Existing chat/reference, chat-eval, held-out and tokenomics tests; lint/format,
agents/core mypy with the known unchanged baseline disclosed. Confirm source
and rubric immutability, finite attempt reservation and privacy guards before
inference. Then registry/provenance, JSON/CSV, added links and whitespace;
bounded independent publication assessment and exact-head CI. No full local
gate restart.

## Completed Work

### P09-T01: Generic evidence obligations reach production inputs

Updated Employee `SYSTEM`, not shared reference instructions or specialist
prompts. The existing actual input-composition test now covers case-visible
and case-free turns, including supplied visibility/status and the new
obligations. No automatic case facts are appended after checks. Updated the
core component guide.

All 188 chat/reference/chat-eval/held-out/tokenomics tests pass. Ruff/format
passes both changed Python files. Agents bare mypy passes 72 source files;
changed-core targeted mypy passes. Whole-core mypy retains the unchanged
unused-ignore baseline at `synthetic/device_provision.py`, with no other
reported error. Dynamic Employee prompt binding changes from
`15c8d0f928396a81` to `7a6da0bab8fab354`; all other development bindings are
identical. Frozen specialist tests pass without any approval edits.

### P10-T01: Fixed-context preflight passed

The bounded capture helper reserved exclusive preflight artifacts and exercised
all six production turns with zero serving calls. Each original user/context
prompt is byte-identical; only the Employee system prefix changes, with the
original reference/role suffix retained. Privacy/task/length checks pass.
Dry-run responses are explicitly not model outputs. Real capture destinations
remain unused; reserve them before the six-call batch.

### P10-T01: Six fresh outputs captured; passive caveat exposed

All six authorized fresh calls returned `gpt-4.1-nano-2025-04-14`, once each,
using 9,629 prompt and 468 completion tokens (10,097 total). Five answers
published and SG-003 was withheld for unsupported status: its partial-source
caveat says "the complete standard is not held in this source", the passive
form of the already supported negative limitation. Capture and preparation
are preserved unchanged; no native judgment has yet run.

This is a directly coupled contract clarification, not authority to relax
case completion or add source evidence. P09-T01 is reopened only to support
that exact passive construction under the existing cited-partial condition,
with full/uncited/affirmative/mixed-claim regressions. Serving allowance is
exhausted; re-publication must use exact-input offline replay. Both prompt
and limited guard semantics will differ from the prior 3/6 comparison.

Prior-head Source projects CI 46763552800 succeeded on published `e62d36d0a`;
it does not cover these new changes.

## Business Alignment

None. The owner correction request does not amend a business artifact or
approve a new operational authority.

## Passive-Limitation Validation and Republication

The additional exact passive construction is accepted only with an actually
cited partial provision. Full/uncited/workflow-only, affirmative, numeric
and mixed case-completion tests reject it as required. All 188 focused
regressions, lint/format and changed-core mypy pass.

The six fresh outputs were then replayed offline with byte-identical captured
system and prompt strings. All six now publish as answers, with zero further
serving calls. Original capture and its five-answer/one-withhold outcome remain
unchanged. This is corrected publication, not yet native quality acceptance.
The unchanged calibrated v3 assessment is next.

## P10-T01: Native Findings and Reporting

The six-item fresh-output assessment completed as
`evalrun_259dd0541d3d4076b56fae073a132d0e`: three passed, three failed,
zero errors. Unchanged calibrated v3 still rejects SG-002 for inferring agent
provenance, SG-004 for omitting absent visible case/award evidence and the
grants-owner handoff, and SG-005 for under-cited boundaries/currentness/gaps.
Generic instructions did not establish an aggregate improvement.

The privacy-scanned
[src/agents/evals/staff_grounding_answer_quality_v1.json](../../../src/agents/evals/staff_grounding_answer_quality_v1.json)
preserves raw outputs, original withhold, corrected publication, native
reasons, source metadata, actual runtime prompt bindings and separate serving
and republication hashes. The guide, registries, dictionary, synthesis,
index and append-only log distinguish fresh inference from zero-call replay.
Historical corpus, rubric, controls and earlier outcome assets are unchanged.

All 207 focused tests pass, including registry/runner/provenance checks.
Native JSON/CSV validation, changed JSON parsing, 19 added local links and
whitespace pass. Lint/format, changed-core mypy and agents bare mypy (72 files)
pass. Core bare mypy still reports only the unchanged unused-ignore baseline
in `synthetic/device_provision.py:127` across 442 files; it is not a pass.
The installed prose detector remains unavailable; writing rules were retained.

The six new serving calls are spent. Two of ten new judge runs are spent;
eight remain. No serving retries, blind native creates or unchanged repeat
judgments were performed. The first read-only waiter failed at SDK import
before opening a result file; the known working runpy entry point retrieved
the existing run without another create. SDK deprecation and Unknown costs
remain disclosed.

Publication needs a bounded independent assessment and exact-head CI.
Further quality work is blocked on new serving authority and a distinct
approach; typed evidence fields are only a proposed next experiment.
The reader remains queued under the owner's quality-first direction.

The output-guard clarification touches a safety control; its small size does
not downgrade that impact. The owner's task-specific instruction keeps the
full local gate stopped and substitutes CI/CD, with no passing full-gate
receipt claimed. Targeted positive/negative checks and independent exact-head
assessment remain required. No operational control or approval is activated.

## Blockers and Remaining Work

P10 bounded publication is complete as `c92e09dbe`: independent turn-5
attestation verified AQ-P01 corrected, 16/16 unchanged assessed hashes and
all 19 changed files. The return is persisted at PR comment 7329208210 before
push. Exact-head Source projects CI 46768737071 is queued, not passed.
All six new serving attempts are spent; zero remain. Eight judge runs remain,
but cannot regenerate answers. The reader remains queued under the explicit
quality-first direction.

The independent publication assessment found one Medium stale-budget
contradiction in this section and no significant runtime defect. The original
finding is preserved in the publication review record; its correction was
independently verified at that exact commit before push. These later tracking
observations are not part of the attested commit.

The owner then selected "Implement a typed-evidence contract and authorize up
to six new paid serving calls, using the existing judge budget". That is a
separate child allowance, not a restoration of these six spent calls.
The next child is `grounding-typed-evidence`; no new serving attempt or judge
run has occurred under its authority.
