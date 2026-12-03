<!-- markdownlint-disable-file -->
# Review: Capstone deck model wording, evals explanation and persona visuals

## Executive Summary

* Assessment: The delivered deck, script, runbook, builder and tests meet the plan and the owner's four directions. The deployed models are named correctly, the evals pages are built from committed result files, page 5 is a 129-word persona page with a portrait and icons, and pages 7 and 8 no longer call the EPC C objective a forecast. Five defects remain, none blocking: two wording errors on the eval pages, a stray PowerPoint lock file committed with the deck, a wrong sentence in a page 64 note, and a few guard and test precision gaps.
* Why this matters: The eval pages are the most challengeable new content. "After seven rubric edits" and "1 to 3 of 6" are each slightly more favourable than the committed evidence, and a CTO who reads the staff-grounding guide will see it.
* Review execution: Complete
* Assessed outcome: Defects found
* Validation coverage: Recorded results only (Build, Verify, four PowerShell guards, native render, 32 tests with 154 subtests, NFR-001 search); this review added read-only deck and evidence comparisons and two helper lanes. No hosted check for commit b19d74553 has been observed.
* Confidence and limitations: High on the deck text, builder diff and eval counts (page 64 counts match every result file). Medium on the tests, because one lane could not import python-pptx. No rehearsal, projector or screen-reader evidence exists.

The assessment above is the reviewer's proposal. Parent Decision Record contains the final decisions and next actions.

## What You May Not Know

* Two of the helper lane's High candidates were rejected after checking. The page 8 Azure figures reconcile to the revised USD source (335 / 1.3028 = 257.14; 465 / 1.3028 = 356.92; 1421 / 1.3028 = 1,090.73; 6,873 / 1.3028 = 5,275.56), and 257.14 coincides with an hours-per-month constant. Page 8 is unchanged by this work apart from the wording.
* The rewrite rules for model names, "Decision 1" and the objective wording changed only the intended pages. A before and after comparison of every page text found no collateral change.
* The owner's latest message asks for larger text-box margins on page 5. It arrived during the review, changes the reviewed page, and is routed with the accepted findings to the follow-up task, not applied here.
* Items seen but outside this task's scope: pages 21 and 22 say staff sign-in "remains outstanding" although the 3 December live-verification note records a test-user Entra sign-in; the page 30 step 7 chip says configured although the same note shows the saved-document buttons live on revision 0000313. Both are existing content and optional follow-ups.

## Findings and Proposed Routes

<!-- rpi:review id=RV-001 -->
### RV-001 [Medium]: Eval counts on pages 31 and 64 are slightly more favourable than the evidence

Page 31 says "after seven rubric edits" and page 64 says "Seven rubric versions". The guide names rubric versions v3, v4 and v5 only, and runs 4 and 5 changed the responses and evidence given to the judge, not the rubric. The guide also records the receipts for runs 1 and 7 as incomplete submissions that were not scored. Separately, "1 to 3 of 6" and the page 64 live row ("1 of 6") leave out the first live rerun, which scored 0 of 6 with bare citation identifiers.

* Related scope: FR-003, FR-004, NFR-003; plan critique PC-004
* Expected behavior: eval figures stated no more favourably than the committed evidence, each with its own label.
* Observed behavior and evidence: src/agents/evals/staff-grounding-guide.md ("Rubric iteration runs (2026-12-02)", lines about runs 1 and 7); docs/reference/research/issue-2741-live-verify-2026-12-03.md ("Staff grounding eval", run 1 0 of 6, run 2 1 of 6); deck pages 31 and 64 text.
* Impact: a panel member can contradict a slide with the repository's own guide.
* Resolution condition: page 31 reads "after seven tuning runs" (and "0 to 3 of 6" or states the 0 of 6 live run); page 64 says "Seven hosted tuning runs" and shows the live row as "run 2: 1 of 6; run 1: 0 of 6"; the runbook and script say the same.
* Proposed destination: rpi-implement
* Smallest useful next action: reword the three strings in the manifest and runbook, rebuild and redeliver.

<!-- rpi:review id=RV-002 -->
### RV-002 [Medium]: A PowerPoint lock file is committed in the deck folder

Commit b19d74553 added `docs/capstone/deck/~$zava-forward-cowork-v2-draft.pptx` (165 bytes), created by PowerPoint while the render helper had the file open.

* Related scope: NFR-002; the delivery of the PPTX and PDF
* Expected behavior: only the PPTX and PDF in the deck folder.
* Observed behavior and evidence: `git ls-files docs/capstone/deck` lists the lock file.
* Impact: an unintended binary in a deliverable folder and the pull request.
* Resolution condition: the file is removed from the index and the render helper no longer leaves it (or it is ignored).
* Proposed destination: rpi-implement
* Smallest useful next action: `git rm` the file and add `~$*` to the ignore rules for the capstone deck folder.

<!-- rpi:review id=RV-003 -->
### RV-003 [Low]: A page 64 note contradicts its own rows

The page 64 notes say every committed run used GPT-6.2 "on six baseline questions". The calibration row uses constructed controls and the tuning row uses the 30-case corpus.

* Related scope: FR-004
* Expected behavior: notes that match the rows.
* Observed behavior and evidence: docs/capstone/source/slides.json record B31 `revised_notes`; staff_grounding_calibration_v3.json items.
* Impact: minor; visible only in notes.
* Resolution condition: the note says every run used GPT-6.2 as judge, six-question runs cover the baseline, calibration uses constructed controls and tuning uses the 30-case corpus.
* Proposed destination: rpi-implement
* Smallest useful next action: edit the sentence.

<!-- rpi:review id=RV-004 -->
### RV-004 [Low]: The page 7 source line drops source names and the notes pointer

The rewritten footer omits "impact assessment", "wave 3" and "assumptions in notes" from the baseline line.

* Related scope: P03-T03; honesty labels constraint
* Expected behavior: the baseline sources and the pointer to the notes stay.
* Observed behavior and evidence: tools/capstone/Invoke-Capstone.ps1 `Update-AudienceCopy` rule for the `Forecast · EHS 2024-25` line; page 7 text.
* Impact: slightly less traceable sources on one off-route page.
* Resolution condition: the footer keeps the source names and "assumptions in notes", on two lines if needed, without overflow in the native render.
* Proposed destination: rpi-implement
* Smallest useful next action: anchor the rule to the prefix, enlarge the footer box height, re-render.

<!-- rpi:review id=RV-005 -->
### RV-005 [Low]: Guard and test precision gaps

The insertion guard still hard-codes the chipless page set, the index jump targets and the navigation literals (the plan asked for lookups); the new `buffer` mutation is refused by the timing arithmetic, so it would still pass if the allowlist were deleted; the model test reads slide text only, not notes; and the manifest records for page 7 and 8 still carry the baseline "Forecast:" title and notes with no source-level check (the builder rewrites them).

* Related scope: P05-T01, P05-T03
* Expected behavior: guards derived from the manifest and mutations that isolate the rule they test.
* Observed behavior and evidence: tools/capstone/Test-DeckInsertion.ps1 (`$Chipless`, `Jumps`, `NavigationCases`, `'buffer'` mutation); tools/test_capstone_pitch_docs.py `test_models_follow_the_deployments_and_gpt_6_judges_only`; docs/capstone/source/slides.json S05 `title`.
* Impact: maintenance cost and weaker regression value; no wrong value found.
* Resolution condition: lookups by code and part for the chipless set and jump targets; the buffer mutant also sets `slot_seconds` so only the allowlist refuses it; the model test also reads notes; a test that every visible and notes string avoids pairing "forecast" with the objective (already present) and that the manifest S05 baseline title is documented as provenance.
* Proposed destination: rpi-implement
* Smallest useful next action: three small edits and one test.

## Parent Decision Record

<!-- Decisions live here. Append events; never rewrite the evidence body above to fit a decision. -->

### Current Disposition

* Based on events: RD-001 to RD-009
* Review execution: Complete
* Final outcome: Defects found
* Finding decisions and next actions: RV-001 to RV-005 accepted for rpi-implement in one child task together with the owner's page 5 margin request
* Decisions still needed: none

This summary is derived from Decision History, not a second decision record. The latest event for a subject governs; refresh this summary after appending decisions and on recovery.

### Decision History

| Event  | Subject       | Decision source | Status or value  | Proposed destination | Final destination | Owner | More information needed | Smallest next action                    | Rationale                                                                      |
|--------|---------------|-----------------|------------------|----------------------|-------------------|-------|-------------------------|-----------------------------------------|--------------------------------------------------------------------------------|
| RD-001 | participation | system          | agent-owned      | none                 | none              | agent | none                    | Compare evidence, record                | Confirmed automatic RPI session, default for Review decisions.                |
| RD-002 | walkthrough   | system          | skipped-auto     | none                 | none              | agent | none                    | none                                    | Agent-owned participation skips per-item questions.                           |
| RD-003 | execution     | system          | Complete         | none                 | none              | agent | none                    | none                                    | Evidence body complete within the plan boundary.                               |
| RD-004 | RV-001        | agent           | accepted         | rpi-implement        | rpi-implement     | agent | none                    | Reword eval strings, redeliver          | Verified against the guide and the live-verify note.                           |
| RD-005 | RV-002        | agent           | accepted         | rpi-implement        | rpi-implement     | agent | none                    | Remove the lock file                    | Verified with git ls-files.                                                    |
| RD-006 | RV-003        | agent           | accepted         | rpi-implement        | rpi-implement     | agent | none                    | Edit the note                           | Verified in the manifest.                                                      |
| RD-007 | RV-004        | agent           | accepted         | rpi-implement        | rpi-implement     | agent | none                    | Keep the source names                   | Verified against the baseline line.                                            |
| RD-008 | RV-005        | agent           | accepted         | rpi-implement        | rpi-implement     | agent | none                    | Tighten guards and tests                | Plan asked for lookups; mutant isolation verified by reading.                  |
| RD-009 | outcome       | agent           | Defects found    | none                 | none              | agent | none                    | Start the follow-up child task          | Five non-blocking implementation defects accepted; owner request added.        |
| RD-010 | continuation  | agent           | child task complete | rpi-implement     | rpi-implement     | agent | none                    | Session acceptance recorded             | Child capstone-slide5-margins-and-review-fixes fixed RV-001 to RV-005 (RV-004 partly: one-line footer box cannot hold the baseline source names, residual risk accepted) and the page 5 margin request; validated, not reviewed; pushed at aa5babc55. |

## Validation Evidence

| Command | Scope | Status | Summary |
|---------|-------|--------|---------|
| Build and Verify (`Invoke-Capstone.ps1`, recorded) | 64-slide package | Passed | 64 slides, 344 members, 120 actions. Not re-run |
| `Test-DeckInsertion.ps1`, `Test-CostStatus.ps1`, `Test-NativeShapes.ps1`, `Test-SourceHashes.ps1` (recorded) | Guards | Passed | Not re-run |
| Native render and audit (recorded) | 64 pages | Passed | 0 text-fit flags; pages 5, 7, 8, 20, 21, 30, 31, 33, 64 inspected |
| `python3 -m pytest tools/test_capstone_pitch_docs.py` (recorded) | Docs and deck | Passed | 32 tests, 154 subtests; a lane without python-pptx saw 12 import errors, an environment limit, not a defect |
| Read-only comparison (this review) | Page text before and after; eval counts; page 8 arithmetic | Passed | No collateral text change; page 64 counts match every result file; page 8 GBP figures reconcile |
| Hosted checks for b19d74553 | Pull request 2761 | Unavailable | Not yet pushed; absent is not success |

## Risks, Blockers, and Residual Work

* Blockers: none
* Remaining active work: none in the plan scope
* Residual work: the accepted findings and the page 5 margin request (child task); owner items in docs/capstone/source/review-2026-12-03.md; optional: pages 21 and 22 sign-in text and the page 30 step 7 chip evidence

## Review Record

### Scope and Evidence

* Task ID: capstone-models-evals-personas
* Review date: 2026-12-03
* Review scope: full task
* Assessed boundary: plan FR-001 to FR-008 and NFR-001 to NFR-004 against commit b19d74553 on branch docs/capstone-product-argument
* Review depth and provenance: standard; default
* Candidate identity: capstone-models-evals-personas, full plan, commit b19d74553
* Review execution: Complete
* Helper use: two lanes, both RPI Reviewer at medium reasoning effort (selected). Lane builder: diff of the builder, guard and test files; 9 candidates, 5 adopted (RV-004, RV-005 merged), 3 rejected or downgraded after verification (Decision 1 rule collateral: none found; Python import errors: environment; persona guard: catalog enforces). Lane claims: deck pages against evidence; 14 candidates, 4 adopted (RV-001, RV-003), 2 rejected (page 8 Azure and inference figures verified), the rest are pre-existing content outside the plan boundary
* Plan: .copilot-tracking/plans/2026-12-03/capstone-models-evals-personas-plan.md
* Plan critique: .copilot-tracking/reviews/plans/2026-12-03/capstone-models-evals-personas-plan-critique.md
* Changes: .copilot-tracking/changes/2026-12-03/capstone-models-evals-personas-changes.md
* Other evidence considered: .copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md; src/agents/evals result files and guide

### Opening Review State

* Interpreted review goal: check that the delivered deck, script, runbook, builder and tests meet the plan and the owner's four directions, and that the figures and claims on the new pages are supported by the committed evidence
* Review scope: full task
* Evidence readiness: plan, critique, changes record and research current; all markers checked; validation recorded
* Acceptance basis: plan requirements and owner direction
* First comparison boundary: delivered PPTX text, manifest, builder and guards diff, tests, eval result files
* Active read-only boundaries: this record and the evidence only
* Authority: the review parent compares evidence and writes findings; final outcome, route dispositions and continuation are recorded in Parent Decision Record
* Initial blockers: none

### Acceptance and Change Coverage

| Requirement or scope | Implementation and validation evidence | Assessment | Finding or rationale |
|----------------------|----------------------------------------|------------|----------------------|
| FR-001 persona page: portrait, four icons, at most 130 words | Page 5 has 129 words, five `Story-5-pic-*` pictures, no disc shapes; test and render | Met | Margin request pending (owner, after the review) |
| FR-002 model names follow the deployments; GPT-6.2 judge only | Pages 20 to 22 and 30; runbook table; test; no collateral rewrite | Met | |
| FR-003 spoken evals slide | Page 31 in the route after page 30, 30 s | Met with gap | RV-001 |
| FR-004 appendix evaluation runs, linked from the index | Page 64, index row 64; counts match result files | Met with gap | RV-001, RV-003 |
| FR-005 route and index numbers | 760 s, buffer 20 s, reserve 120 s; index and references remapped; code-to-page test | Met | |
| FR-006 script, runbook, notes | Script SAY for page 31, runbook beat and fallback, table of models | Met | |
| FR-007 open items | review-2026-12-03.md open decisions include model, scores, run 7, portrait, April 2030 | Met | |
| FR-008 objective not forecast | Pages 7 and 8 text and notes; test | Met | RV-004 (footer detail), RV-005 (source title) |
| NFR-001 media provenance and no tenant identifiers | Catalog entries with hashes and licence; search clean | Met | |
| NFR-002 guards, tests, render | All pass | Met with gap | RV-002 (lock file), RV-005 |
| NFR-003 figures labelled, not overclaimed | Counts, labels, limits strip | Met with gap | RV-001 |
| NFR-004 one claim, at most about 110 words, palette and fonts | Page 31 about 110 words; page 5 129 under its own budget | Met | |
| Implementation-time plan updates | Remap applies to authored numbers only; chip shortened | Met | Rationale and evidence recorded in the changes record |

### Critique and Follow-Up Assessment

* Latest critique dispositions: PC-001 to PC-014 dispositioned; PC-009 accepted with risk (owner confirms showing scores)
* Material revisions: two implementation-time updates, both recorded
* Dependent-work pause assessment: no early resumption
* Justification assessment: supported

| Follow-up item | Why outside immediate scope | Owner or next action | Assessment and route |
|----------------|-----------------------------|----------------------|----------------------|
| Pages 21 and 22 sign-in text; page 30 step 7 chip | Existing content, not changed by this plan | Owner or later issue | Distinct optional follow-up |
| Rehearsal, owner confirmations | Owner decisions | Owner | Distinct follow-up |

### Reviewer Self-Check

* [x] Every supplied requirement, criterion, update, critique disposition, validation result and follow-up has an assessment or explicit gap.
* [x] Findings are evidence-grounded, severity-graded, with expected and observed behavior, a resolution condition and one route each.
* [x] Execution status, assessed outcome, validation coverage, limitations and routes are consistent.
* [x] The summary is scoped and advisory; coverage separates demonstrated gaps from unassessed behavior.
* [x] Standard depth: material boundary covered once without cosmetic feedback.
* [x] The review mutated no source, plan or changes record, wrote only this record, ran no validation, and verified every helper candidate at its cited evidence before recording it.
* Checked boundary: plan requirements, deck pages 5, 7, 8, 20 to 22, 30, 31, 64, builder and guard diff, tests, eval result files, committed files in the commit
* Missing or limited evidence: no hosted checks, rehearsal or screen-reader evidence; page 21 identity count and portrait provenance not independently checked
