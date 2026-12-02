---
description: Typed Employee reference-evidence implementation and bounded comparison
ms.date: 2026-12-01
---

# RPI Changes: Grounding Typed Evidence

## Metadata

* Task ID: `grounding-typed-evidence`.
* Implementation date: `2026-12-01`, inherited session date.

## Execution Status

* Status: Partial.
* Declared scope: full plan.
* Completed markers: P11 and P11-T01.
* Remaining markers: P12-T01 (independent publication and exact-head CI).

## Execution Summary

Typed advisory parsing, actual metadata composition and per-section lexical
support are implemented and covered by 211 focused tests. Six new serving
attempts were captured; initial and corrected-runtime native v3 assessments
each accepted 2/6. The correction replay made no new serving call. Both
reports and unresolved semantic findings are retained. Publication assessment
and exact-head CI remain; quality acceptance is not established.

## Scope and Status

Full plan: [.copilot-tracking/plans/2026-12-01/grounding-typed-evidence-plan.md](../../plans/2026-12-01/grounding-typed-evidence-plan.md).
P11-T01 is complete and P12-T01 awaits publication gates. Six of six new
serving attempts and four of ten extension judge runs are spent. Zero serving
calls and six judge runs remain; earlier twelve serving calls stay spent.

The existing topic and open PR 2682 match this continuation. Existing dirty
files are this conversation's tracking updates, not unrelated work.
Parent `c92e09dbe` is published/attested and passed all 18 jobs in Source
projects CI 46768737071. That result does not cover this new implementation.
The owner's full local gate stop remains in force; no merge is authorized.

## Validation

| Check | Result | Qualification |
| --- | --- | --- |
| Focused chat/reference/eval/held-out/tokenomics/registry/provenance | 211 passed | Final corrected source and both reports |
| Ruff/format and whitespace | Passed | Four changed Python files |
| Agents bare mypy | Passed, 72 files | CI-equivalent invocation |
| Changed-core mypy | Passed | Not a whole-core pass |
| Whole-core bare mypy | Failed baseline, 442 files | Only unchanged `synthetic/device_provision.py` unused-ignore remains |
| Six zero-call preflights | Passed | Exact original user/context equality |
| Corrected replay | Passed | Identical system/user/raw outputs, zero inference |
| Native calibrated v3 | Both completed, 2/6 each | Zero errors; no quality acceptance |
| Canonical JSON/CSV validator | Valid | Unchanged 30-case corpus |
| Recursive report scans | Passed before writes | Source excerpts/full citation text omitted |
| Independent assessment and new-head hosted CI | Pending | Prior c92 success does not cover this delta |

## Completed Work

### Typed advisory evidence responsibility

* Related task: P11-T01.
* Files: [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py),
  [src/core/tests/test_reference_grounding.py](../../../src/core/tests/test_reference_grounding.py),
  [src/agents/src/zava_forward/agents/chat_eval.py](../../../src/agents/src/zava_forward/agents/chat_eval.py),
  [src/agents/tests/test_chat_eval.py](../../../src/agents/tests/test_chat_eval.py)
  and [src/core/README.md](../../../src/core/README.md).
* Explicit advisory turns with retained references now require strict evidence
  kinds, scope pointers and a separately cited handoff. Actual visibility and
  limits/gaps are reconciled before validation. Each section has its own support
  check; assembled text retains isolation/action/regulatory checks and bounds.
  Legacy, omitted-reference and reference-free paths remain unchanged.
* Validation: 211 focused tests passed; four new table-driven methods.
  Ruff/format passed. Agents bare mypy passed 72 files and changed-core mypy
  passed. Corrected new test typing errors; whole-core mypy now retains only
  the unchanged `synthetic/device_provision.py` unused-ignore baseline.
* All six zero-call preflights passed with exact original user/context equality,
  unchanged public bundles and only the expected conditional system change.
  No new serving or judge attempt was used for preflight.

## Pre-capture Status (Historical)

P11-T01 is complete. P12-T01 is next. The six-attempt capture has exclusive
new receipt paths and persists each physical attempt before effect.
Serving allowance: six authorized, zero spent. Judge allowance: eight remain.

### Genuine typed capture

P12-T01 captured exactly six new `gpt-4.1-nano-2025-04-14` responses, with
no retries: 11,045 prompt plus 773 completion tokens, 11,818 total.
Original questions/public bundles and user/context bytes stayed fixed.
The application published SG-001/002/005 and withheld SG-003/004/006.

SG-003 used a new unsupported `complete` construction. SG-004 returned an
empty answer with uncited handoff instead of the explicit abstention shape.
SG-006 used source ID `reference/status` as its basis rather than the
specified `reference-status` kind. SG-002 still inferred agent background
from a supplied policy source. These outputs and original reasons are
preserved; no response rewrite or scoring exception is applied.

Serving allowance: six of six spent, zero remain (earlier twelve also remain
spent). The third of ten extension judge runs is reserved before submission;
seven remain unreserved. The comparison will assess actual published output,
not substitute raw text for withheld replies.

## Implementation-Time Plan Updates

### Measured identity and partial-caveat corrections

* P12-T01 native v3 completed: two passed, four failed, zero errors.
  The original scanned report is retained unchanged.
* The supplied status ID and its hyphenated kind are unambiguous aliases;
  accepting only that exact identity preserves kind separation. The measured
  "complete standard is a licensed document not held in this source" clause
  states the same cited-partial-source limitation as the existing exceptions.
* Normalize only that status-kind alias and mask only that exact negative
  clause under the existing actually-cited-partial condition. Wrong kinds,
  full/uncited, affirmative, numeric and mixed-completion negatives remain.
* This is an evidence-backed local contract clarification within the owner's
  requested correction work, not new inference or a rubric change. P12's
  current requirements now explicitly preserve the original result and permit
  one distinct zero-inference corrected-runtime assessment. No new test methods,
  source snapshots, model instructions or specialist approvals are added.
* Three of ten extension judge runs are spent. A fourth may be reserved only
  after focused controls and exact-input offline replay pass; six would remain.

The correction controls passed 157 focused tests plus lint/format. Saved-output
replay asserted exact captured system/user inputs and reused raw responses,
with zero model calls. Five answers publish; SG-004 remains withheld rather
than displaying its uncited handoff. The fourth extension judge run is now
reserved for that distinct corrected runtime, leaving six unreserved.

## Business Alignment

* None.

## Blockers and Remaining Work

* P12-T01 needs independent publication assessment, exact-commit attestation
  and its own exact-head hosted CI.
* Semantic quality remains 2/6: SG-002 provenance, SG-004 malformed abstention,
  SG-005 omitted boundary citation and SG-006 flattened source authority.
  No further serving allowance remains. Do not select an unchanged judge run.

## Follow-Up Items

* Reference reader remains queued.
* Wider specialist and expert acceptance are not established by this six-case
  Employee comparison.
