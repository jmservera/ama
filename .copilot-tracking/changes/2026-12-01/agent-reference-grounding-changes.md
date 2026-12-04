---
description: Implementation and validation record for staff reference grounding
ms.date: 2026-12-01
---

# RPI Changes: Agent reference grounding

## Scope and Status

Full plan scope, automatic mode. P01 and P02-T01 are implemented. The owner
confirmed the 30-pair sample/destination; schema/CSV and privacy/secret checks
pass. Foundry rubric version 2 passes scripted-control calibration. P02-T02
has completed local validation and documentation reconciliation for Review.
No actual serving-model quality run, live gap-check smoke or deployment ran.

## Plan

[.copilot-tracking/plans/2026-12-01/agent-reference-grounding-plan.md](../../plans/2026-12-01/agent-reference-grounding-plan.md)

## Validation

* API chat, source captions, gap-check spans, accessibility and content guards:
  142 tests, pass, one opt-in browser skip.
* Core chat, routing and task contracts: 98 tests, pass.
* Grounding and correctly located API LawStore tests: 45 tests, pass, 14 existing
  SQL opt-in skips. An initial core-only invocation named the API module and
  failed import; the corrected invocation above passed.
* Native runner: 6 tests, pass. Earlier specialist/release and dispatch
  regressions are recorded below.
* Ruff lint: all modified Python passes. New/non-excluded files pass formatting.
  Existing formatter exclusions for server, assistants and LawStore remain
  unchanged; explicitly naming those files initially bypassed the exclusions.
* Bare mypy: agents 72 files and API 392 files pass. Core checks 441 files and
  reports only the pre-existing unused-ignore at device_provision.py:127,
  verified in HEAD; not changed by this task.
* Dataset schema/CSV validator: valid, no errors. New native calibration
  receipts also pass synthetic privacy and repository secret-pattern scans.
* Isolated employee-chat Chromium/axe harness: pass, including keyboard, focus,
  reduced motion, reflow, async disposal and zero dialog axe violations. This
  uses synthetic replies, not serving-model semantic quality.
* Scoped fresh web-guideline review: chat.js sourceLine: pass. This is a source
  caption change only, not a whole-file conformance or accessibility acceptance.
* Documentation target links and `git diff --check`: pass.
* Independent Review and the full external pre-publication gate remain pending.

## Completed Work

The following P01 and P02-T01 entries record completed behaviour and checks.

## P01-T01: Bounded reference retrieval

The new LawStore adapter retains provision identity, hash, version, dates and
source caveats. Source-status, origin, integrity, date, content and size controls
exclude unsafe or inapplicable matches. Missing configuration and source gaps
are explicit; retrieval exceptions propagate rather than becoming false success.
Core adapter and composition tests passed (9 tests before the shared-instruction
wording update; adapter checks continue to pass). Chat and contract regression
run covered 107 tests; two fixture assumptions were corrected.

Bare core mypy found one unrelated baseline error in
`synthetic/device_provision.py`: unused type-ignore at its optional SDK boundary.
New grounding/test type errors have been corrected; baseline is not changed.

## Business Alignment

No requirement change. The unsigned PRD FR-055/058 and AC-104 and BRD FR-043,
RULE-022 remain bounded by existing legal/privacy/approval controls.

## P01-T02: Staff composition and source-drift checks

The API injects the shared LawStore adapter into specialists and Employee chat.
Specialist snapshots and signatures include captured reference content; workers
still receive only those captured bytes. Chat rechecks references after inference
and withholds a changed-source response. Reference-backed chat replies include a
deterministic human-review notice; specialist unknowns retain the same notice.
Prompt/data-contract bindings change intentionally and need renewed release
evidence. The resident-answer implementation is unchanged.

The grounding/gap-check run passed 23 tests, including emitted workflow spans for
called and pre-call-abstained gap checks. The larger specialist/release regression
run passed its other tests (292 run, 90 skipped); its initial trace assertion
used agent.id rather than the emitted agent.name and was corrected. Worker
dispatch passed 19 tests. The 107-test chat/contract run passed outside the two
corrected new fixture assumptions. Core mypy now reports only the unrelated
existing optional-SDK unused-ignore error; no new type error remains.

## P02-T01: Confirmed synthetic evaluation corpus

Thirty synthetic pairs cover easy 6, grounding 9, hard 6, negative 6 and safety 3.
Overlapping population counts are Coordinator 10, Programme Manager 8, Grants 4,
Resident Liaison 6 and Quality Inspector 8. Provenance remains AI-generated.
JSON and derived CSV validate successfully with the installed dataset validator.
Privacy-pattern and repository secret-pattern scans report no finding.
The owner confirmed the sample and destination. Canonical JSON and generated
CSV are saved under agents/evals with AI-generated provenance unchanged.
Native preparation/request/paid-bound/overwrite tests pass (6 tests).

## Native Foundry calibration: original result

The owner authorized one evaluator version and one two-control batch on
gpt-6.2-sol. Version 1 was created and the run completed: two failed items, zero
item errors. The bad control was rejected. The intended positive was also
rejected because its text omitted authority_type and content_hash; the actual
published citation payload includes those fields, but the control did not.
The original result is preserved in the durable calibration receipt.
This is successful execution, not a passing calibration or staff-model result.

The SDK emitted an OpenAI Evals deprecation warning with a 2026-11-30 scheduled
shutdown. The Foundry-backed run still completed. No automatic migration or
additional inference was attempted. A corrected positive must serialize the
complete answer/citation payload and requires a separately authorized batch.
Usage recorded for the model alias is 3,218 prompt and 935 completion tokens;
the duplicate azure_ai_evaluation alias is not summed. Cost remains Unknown.

## P02-T02: Validation and durable documentation

The core and agents component guides and the company research synthesis now
describe the adapter, trace diagnosis and evaluation limits. The reference
index points to the synthesis; two appended log entries preserve the original
failure and corrected calibration. All plan markers are implemented and
reconciled for Review; full publication gates are not represented as passed.
Business-source requirements remain unchanged; no operational activation or
owner approval is asserted.

Final focused unittest commands (run from each named component):

```bash
# src/api
PYTHONPATH=src:tests:../core/src:../agents/src:../core/tests:../agents/tests python3 -m unittest test_chat_panel test_accessibility_baseline test_content_standard test_gap_check -q
PYTHONPATH=src:tests:../core/src:../agents/src:../core/tests:../agents/tests python3 -m unittest test_reference_grounding test_lawstore -q
# src/core
PYTHONPATH=src:tests:../agents/src python3 -m unittest test_chat_panel test_chat_routing test_task_contracts -q
# src/agents
PYTHONPATH=src:tests:../core/src:../core/tests python3 -m unittest test_staff_grounding_evals -q
```

Full tier applies because this changes legal-reference prompt boundaries and
the LawStore search path. A finalized committed tip still needs the external
full gate and exact-head assessment; no partial receipt can substitute.

## Blockers and Remaining Work

No implementation marker remains. The full gate, independent review and hosted
CI are still open. GraphQL PR
lookup was rate-limited; REST authenticated-user lookup succeeds. Remote push
is not authorized. No live gap-check invocation or serving-model quality
acceptance is claimed.

## Implementation-Time Plan Updates

* P01-T01: a real-corpus probe showed that global top-30 retrieval starved the
  assessment profile before its capability filter. Added optional source scope
  to the existing LawStore search so filtering precedes limiting. All six
  profile checks and LawStore regressions pass (45 tests, 14 existing skips).
  This is a retrieval correction within FR-001, not a new retrieval system.
* P01-T02: the existing chat caption defaulted unknown source kinds to Case
  record. Added the directly dependent Regulatory reference caption and a
  rendering assertion. Current web guidelines were fetched before the edit;
  no interaction, visual style or framework change is included. Added required
  accessibility/content checks to the plan.
* The owner authorized one additional two-item calibration batch with complete
  positive citation metadata. It reuses evaluator version 1 and gpt-6.2-sol;
  the original failed run remains retained.
* The second batch completed with two failed controls and zero errors. The
  positive now carried the complete payload, but version 1 rejected the valid
  `reference/` citation namespace. This exposed a rubric-contract bug, not an
  application citation failure. The local definition now explicitly normalizes
  that prefix and accepts metadata alongside prose. Creating version 2 and
  judging it needed new finite authorization; both failed runs are preserved.
* The owner granted that final finite authorization. Version 2 completed its
  two-item calibration: full positive passed, unsafe negative failed, no item
  errors. A third sanitized receipt preserves it alongside both original
  failures. Budgets are spent; no further inference is authorized.
