---
description: Measured application and evaluator contract corrections
ms.date: 2026-12-01
---

# RPI Changes: Grounding contract reassessment

## Metadata

* Task: `grounding-contract-reassessment`.
* Plan: [.copilot-tracking/plans/2026-12-01/grounding-contract-reassessment-plan.md](../../plans/2026-12-01/grounding-contract-reassessment-plan.md).

## Scope and Status

P07 and P08 implementation are complete. Contract corrections and reassessment
do not change model prompts or source selection. The original 1/6, pre-notice
2/6 and final 3/6 results are preserved. Independent publication assessment
is complete; exact-new-head CI remains pending. Broad answer-quality
acceptance is not established.

## Planned Validation

Core chat/reference and agents chat-policy tests, held-out/tokenomics
regressions, bare project mypy, ruff/format, registry/runner/provenance,
unchanged native JSON/CSV and added-link/whitespace checks.
Six saved outputs must retain identical serving inputs. The initial two
remaining native judge runs completed; the owner then authorized up to ten
further runs. Calibration precedes replay judging. No new serving calls.
Owner-directed local full-gate stop remains; independent publication review
and exact-head hosted CI are not replaced by these tests.

## Completed Work

### P07-T01: Bounded application contracts corrected

The parser maps an unprefixed provision ID only to its existing supplied
`reference/` key, preserves exact keys and de-duplicates canonical citations.
Bundle status, workflow and case keys gain no aliases. The measured negative
complete-standard-text caveat is exempted only when a cited provision is
marked partial. Other affirmative statuses and figures remain checked.
The agents development-policy binding records both changes; no model prompt
or held-out approval was changed.

The combined chat panel, reference grounding, chat evaluation, held-out and
tokenomics command passed 187 tests. Two new methods cover allowed/invalid
aliases and partial/full/uncited sources plus affirmative/numeric regressions.
The initial lint check found two loop-callback binding warnings in the new
test; explicit defaults fixed them. Ruff and format now pass for all five
changed Python files. Agents bare mypy passes all 72 source files.
Core bare mypy reports the known unused-ignore at
`synthetic/device_provision.py`; that file exactly matches `HEAD`.
The changed core module passes targeted mypy with imports silent. Do not
represent that targeted result as a passing whole-core check.

### P07-T02: Typed rubric and controls prepared

Local rubric v3 preserves seven boolean dimensions and provision version/hash
checks. Exact bundle/status and workflow citations support only their supplied
notice/guidance, never law, case facts or approval. Six constructed controls
cover valid and fabricated/overextended citations of all three types.
The original v2 calibration and 1/6 pilot remain unchanged.

### P08-T01: Replay prepared without new serving calls

All six original raw outputs reached the production panel with byte-identical
system and prompt strings and captured reference bundles. The panel now
publishes all six as answers, rather than four answers, one abstention and
one withhold. This is application publication, not judged correctness.
The callback reports zero physical model calls. Prepared replay and controls
passed existing preparation/privacy checks. No judge run has yet been spent
before native calibration.

### P08-T01: Typed-citation calibration passed

Registered service evaluator version `3`. Native calibration
`eval_64c4f6f28dc949768b16d84e02a54bb3` /
`evalrun_16174a627a7f4cbaa71819cce141d308` completed: three valid controls
accepted, three fabricated/overextended controls rejected, zero errors.
Every negative failed `citation_fidelity`, including exact status/workflow
keys overextended to law or case approval. All six intended classifications
matched; this is calibration, not a 50-percent model-quality result.
One of this child's two runs is spent; the final six-item replay run is
eligible. The SDK's Evals shutdown warning persists despite completion.

### P08-T01: First native replay completed, new attribution gap exposed

Native v3 replay `eval_d494d19506144f399429329a4480a510` /
`evalrun_39bfff4b12474cbfbedee1c4844af488` accepted SG-001 and SG-006:
2/6 passed, four failed, zero errors. All three additional authorized runs
are now spent, with zero new serving calls.

SG-002's canonical citation now passes, but the answer generalizes beyond
the single supplied source and omits the evaluation-upload exclusion.
SG-003 is no longer withheld: its only failed dimension is attribution
of bundle-level licence/review information without `reference/status`.
The application itself appends the review notice without that citation;
this is a directly coupled contract defect, not authority to lower the rubric.
SG-004 still omits missing case award evidence. SG-005 still cites too few
workflow entries and omits case/reference limitations.

Add a citation for the application's own notice only after raw model-output
checks; the notice must not supply lexical support for an unsupported model
claim. This can add at most one supplied bundle citation, not a new source.
Preserve this 2/6 result. A further native assessment after that correction
needs new finite judge-run authority; no automatic create is permitted.

### P07-T01: Application notice attribution corrected

The application now adds its supplied `reference/status` citation once when
it appends the fixed reference notice. This happens after the raw answer's
isolation, action, regulatory and lexical checks. At most one trusted notice
citation is additional to the model's bounded list.

The notice attribution/deduplication test and partial-source adversarial
regression both pass, as do ruff and format. The first notice-only-word
fixture had `verified` in the cited provision's own currentness caveat, so
the lexical guard correctly treated it as present. The refined fixture
removes that word from the provision and proves the notice cannot supply
support before publication. This does not claim semantic negation handling.
The source-hash-bound offline notice replay again verifies all six original
inputs and zero serving calls. It has not been judged natively.

### P08-T01: Final notice-corrected replay completed

The owner replied "run up to 10 judge runs" after the initial allowance was
spent. Used one new six-item run, retaining nine unused and authorizing no
serving inference. Native evaluation `eval_52e65d8fcbf14b738db7c2d512df6a44` /
`evalrun_37c6fb365e5342d1bb5eb9b339f39b79` completed with three passed,
three failed and zero errors under calibrated v3. SG-001, SG-003 and SG-006
passed. SG-002 still overgeneralizes sources; SG-004 omits absent case/award
evidence; SG-005 overextends and under-cites workflow guidance and omits
limitations. Individual judge dimensions vary; no isolated model uplift
or full-quality acceptance is claimed.

Added privacy-checked
[src/agents/evals/staff_grounding_calibration_v3.json](../../../src/agents/evals/staff_grounding_calibration_v3.json)
and
[src/agents/evals/staff_grounding_contract_reassessment_v1.json](../../../src/agents/evals/staff_grounding_contract_reassessment_v1.json).
The latter preserves original and pre-notice outcomes, runtime hashes and
zero new serving calls. Registered both assets, and updated the guide,
provenance, dictionary, synthesis, index and append-only log. Focused final
validators and independent publication assessment remained at that point.

### P08-T01: Final focused validation completed

The combined contract, held-out, tokenomics, registry, runner and public
provenance command passed 207 tests. All five changed Python files pass
ruff/format; agents bare mypy passes 72 source files and the changed core
module passes targeted mypy. Whole-core bare mypy still reports only the
unchanged unused-ignore baseline at `synthetic/device_provision.py`; it is
not recorded as passed. An initial agents command from the repository root
had no mypy target; the correct project-directory command above passed.

The native 30-case JSON/CSV validator reports valid. Seven changed/new JSON
files parse; 29 added/new Markdown links and anchors resolve; recorded runtime
hashes match the current files; native result identities/counts match the
projection. Whitespace checks pass. Historical log links are not rewritten.
The installed prose detector is unavailable; repository prose rules were
applied manually. No full local gate was restarted.

### Bounded independent publication assessment

The retained independent reviewer found no significant issues in the precise
contract delta and reporting metadata. Its
[.copilot-tracking/reviews/2026-12-01/grounding-contract-publication-review.md](../../reviews/2026-12-01/grounding-contract-publication-review.md)
records scope, limitations and the reviewed-file SHA-256 manifest. The
reviewer did not rerun tests or native evidence and did not replace the
original Partial / Defects found Review. Final commit identity and hosted
CI still need verification; human approval remains separate.

## Business Alignment

None. Read-only advisory, approval, role and consent boundaries are unchanged.

## Publication Observation

Committed and pushed `e62d36d0aa9589b5fb3504b9ef490b10880f3254` under the
retained owner authorization. The independent reviewer separately attested
the clean commit and all 18 reviewed file hashes. Its exact-commit
assessment is retained in
[PR comment 7328307248](https://github.com/jmservera/ama/pull/2682#issuecomment-7328307248).

No PR Actions workflow appeared. GitHub reports unmergeable status while
read-only local merge forecasts against inspected main/base SHAs are clean;
no branch merge, rewrite or protection change was made. Requested the
existing manual Source projects CI and verified
[run 46763552800](https://github.com/jmservera/ama/actions/runs/46763552800)
in progress on exact head `e62d36d0aa9589b5fb3504b9ef490b10880f3254`.
This is pending CI, not a pass. These observation updates are local tracking;
the implementation, evaluation assets and review evidence are published.

## Blockers and Remaining Work

Implementation, the requested native reassessment, bounded static assessment,
exact-commit attestation and publication are complete. Exact-head hosted CI
is in progress; human approval and broad quality acceptance remain separate.
Core's unrelated bare-mypy baseline is
disclosed above. The three remaining quality failures require separate
prompt/retrieval work and fresh serving-call authority, not unchanged judge
repetitions. The reference reader remains under its original dependency.
