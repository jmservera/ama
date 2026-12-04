<!-- markdownlint-disable-file -->
# Review: Capstone product argument, v3 brief and physical placement

## Executive Summary

* Assessment: The delivered deck, speaker script and runbook meet the v3 brief's acceptance checklist, including the placement correction (commit 31271f4). Two non-blocking gaps remain: the traced-question slide does not name the model the brief listed, and the appendix architecture pages still show a model pair that the runbook contradicts.
* Why this matters: The deck goes to the panel as a PDF. A CTO who compares page 30 with pages 20 to 22 will see two different model stories, and the runbook says the employee deployment binds GPT-4.1 nano.
* Review execution: Complete
* Assessed outcome: Defects found
* Validation coverage: Recorded results only (pytest 28 tests and 86 subtests, Build and Verify, four PowerShell guards, native PowerPoint render of 62 pages). This review ran only read-only comparisons of the deck, manifest and brief. No hosted check for head 31271f4 has been observed.
* Confidence and limitations: High on placement, order, page remapping and the acceptance checklist, because each was compared against the delivered PPTX. No plan, critique or changes record exists for this ad-hoc brief, so the brief and the repository diff form the acceptance basis. No rehearsal, projector or screen-reader check was performed.

The assessment above is the reviewer's proposal. Parent Decision Record contains the final decisions and next actions, or states that decisions are pending.

## What You May Not Know

* The brief says to keep physical appendix page numbers stable, and also to insert the two new slides after slide 4 and after the demo. Both cannot hold. Appendix pages B01 to B27 moved from 29 to 55 to 33 to 59, and B28 from 56 to 60. The Q&A index on page 32 and every page reference in the current docs were remapped. The reorder changed only page-number labels: a text comparison of all 62 pages against the pushed head 73bbfb6 found no other difference. Historic reviews keep the old numbering by design.
* The per-home range reads GBP 0.61 to 1.15, not 0.62 as in the brief, because 9,558.32 / 15,600 is 0.6127.
* The panellist beat has not been preflighted, the live image may predate the saved-document dialog (step 7 on page 30 is marked configured), and the pilot placeholders are intentionally open.
* Commit 31271f4 is local. The remote branch and PR 2761 are at 73bbfb6, so the PR body still describes the old placement.

## Findings and Proposed Routes

<!-- rpi:review id=RV-001 -->
### RV-001 [Medium]: Model naming differs between the traced slide, the appendix and the runbook

The brief's step 5 reads "gpt-4.1 / gpt-4.1-mini". Page 30 says "Azure OpenAI; finite limits; the answer shows its model label" and names no model, which avoids a claim the runbook does not support. Pages 20, 21 and 22 still print "gpt-4.1-mini · gpt-4.1". The runbook states that both employee generative aliases bind GPT-4.1 nano and that only the resident assistant binds GPT-4.1 mini.

* Related scope: Brief Change 2 step 5; acceptance item "one spoken slide shows the architecture through a single demo question"
* Expected behavior: One model statement across the spoken slide and the appendix pages that a panel member can open, consistent with the deployment evidence.
* Observed behavior and evidence: Deck text on pages 20 to 22 and 30 (read from docs/capstone/deck/zava-forward-cowork-v2-draft.pptx); docs/capstone/demo/runbook.md lines 85 to 87; infra/main.bicep line 142 (`chatModelName` default `gpt-4.1-nano`).
* Impact: A technical panellist can read the mismatch as an inaccurate architecture claim. The page 30 wording is safe but loses the specificity the brief asked for.
* Resolution condition: Owner confirms the model wording; pages 20 to 22 and the page 30 step 5 caption then state the same thing, or each page says why it differs (employee versus resident deployment).
* Proposed destination: rpi-plan (content decision), then rpi-implement
* Smallest useful next action: Decide between naming "GPT-4.1 nano (employee)" on page 30 and the appendix, or keeping the generic label and adding a one-line note to pages 20 to 22.

Pages 20 to 22 predate this work, so the mismatch is not a regression.

<!-- rpi:review id=RV-002 -->
### RV-002 [Low]: The persona page and its 40-second script are the densest spoken content added

The persona grid on page 5 carries about 206 words of visible text and the script gives about 105 words for 40 seconds. The owner asked twice to avoid text walls. The grid follows the brief's five columns and four rows, and the render inspection found no overflow, so this is a pacing and density risk rather than a defect.

* Related scope: Brief Change 1; owner instruction on text walls (first slides)
* Expected behavior: A spoken slide the presenter can deliver in about 40 seconds without reading it.
* Observed behavior and evidence: Word counts from the delivered PPTX (page 5: 206, page 30: 154, page 24: 124, page 6: 101); the review-2026-12-03 open items already list the S24 speech as tight.
* Impact: If the first rehearsal runs over, the 50-second buffer absorbs it but the 2:00 Q&A reserve is the next casualty.
* Resolution condition: One timed rehearsal of pages 5 and 30 and the final demo beat, with a trim of the Asks or Gets text if the 40-second slots overrun.
* Proposed destination: follow-up (owner rehearsal)
* Smallest useful next action: Time the persona beat aloud once; trim only if it exceeds 45 seconds.

## Parent Decision Record

<!-- Decisions live here. Append events; never rewrite the evidence body above to fit a decision. -->

### Current Disposition

* Based on events: RD-001 to RD-007
* Review execution: Complete
* Final outcome: Defects found (accepted findings need implementation work; no implementation was done in this review)
* Finding decisions and next actions: RV-001 accepted, route rpi-research (deployed Azure models, evaluation design) then rpi-plan and rpi-implement; RV-002 accepted, route rpi-implement (trim persona text, Aadi Kapoor portrait and icons), with an evidence check of the Entra source first
* Decisions still needed: none

This summary is derived from Decision History, not a second decision record. The latest event for a subject governs; refresh this summary after appending decisions and on recovery.

### Decision History

Append events in order. Never rewrite or delete an earlier row. The latest event for a subject is current.

| Event  | Subject       | Decision source | Status or value                  | Proposed destination | Final destination | Owner | More information needed | Smallest next action                | Rationale                                                  |
|--------|---------------|-----------------|----------------------------------|----------------------|-------------------|-------|-------------------------|-------------------------------------|------------------------------------------------------------|
| RD-001 | participation | system          | user-owned                       | none                 | none              | owner | none                    | Walk through findings one at a time | Standalone review; the user requested the review directly. |
| RD-002 | execution     | system          | Complete; proposed Residual work | none                 | none              | owner | none                    | Resolve RV-001 and RV-002           | Evidence body complete within the brief and diff boundary. |
| RD-003 | walkthrough   | user            | completed (2 items)              | none                 | none              | owner | none                    | none                                | Items walked one at a time with the owner.                 |
| RD-004 | RV-001        | user            | accepted, scope widened          | rpi-plan             | rpi-research      | owner | Models actually deployed in Azure; where GPT-6.2 is used | Read deployed model bindings and eval setup, then plan wording on pages 20 to 22, 30 and the runbook | Owner: "align model wording to the actual models we are using on presentation and runbook, check what's deployed in Azure". |
| RD-005 | RV-001 addition | user          | accepted new content             | none                 | rpi-plan         | owner | Evidence for the evals claim | Plan a short explanation of evals (how we know the agents answer correctly), noting GPT-6.2 is used only for evals | Owner: "GPT6.2 is only used for evals, explain evals in the presentation too". |
| RD-006 | RV-002        | user            | accepted, scope widened          | follow-up            | rpi-implement     | owner | Source and permission for Aadi Kapoor portrait in the Entra tenant | Trim the persona text; replace initials with a portrait for Aadi Kapoor and relevant icons | Owner: "trim the persona text, use pictures for Aadi Kapoor (extract them from entra-azure) and some relevant icons instead of the initials". |
| RD-007 | outcome       | system          | Defects found                    | none                 | none              | owner | none                    | Hand off to the routes above        | Accepted findings carry implementation work. |

## Validation Evidence

| Command | Scope | Status | Summary |
|---------|-------|--------|---------|
| `python3 -m pytest tools/test_capstone_pitch_docs.py` (recorded from the delivery run) | Capstone documentation tests | Passed | 28 tests and 86 subtests at 31271f4. Not re-run by this review. |
| `Invoke-Capstone.ps1 -Action Build` then `-Action Verify` (recorded) | PPTX and PDF package | Passed | 62 slides, 117 actions, 331 package members. Not re-run. |
| `Test-DeckInsertion.ps1`, `Test-CostStatus.ps1`, `Test-NativeShapes.ps1`, `Test-SourceHashes.ps1` (recorded) | Placement, cost status, native shapes, hashes | Passed | Added pages sit at their specified positions and sections; 32 native-shape checks. Not re-run. |
| Native PowerPoint render of 62 pages (recorded) | Visual fit | Passed with limits | 0 new text-fit flags; 117 PDF jump destinations match the PPTX. No projector or screen-reader check. |
| Read-only deck comparison (this review) | Delivered PPTX against manifest and 73bbfb6 | Passed | 39 code-to-page references correct; Q&A index rows equal the B-page positions; 0 navigation chips or stripped fragments on spoken pages; 0 CareNova text; "About GBP 1 per home a year, illustrative" on page 24; pilot placeholders visible on pages 24 and 28; no non-numeric text change between 73bbfb6 and 31271f4 across 62 pages. |
| Hosted checks for 31271f4 | Pull request 2761 | Unavailable | Commit not pushed; nothing observed. Absent is not success. |

## Risks, Blockers, and Residual Work

* Blockers: none
* Remaining active work: none in implementation scope
* Residual work: (1) push 31271f4, refresh the PR 2761 body for the new page numbers and read exact-head hosted checks, owner: delivery session; (2) owner items already listed in docs/capstone/source/review-2026-12-03.md: pilot values, panel casting, slot length, panellist-beat preflight, saved-document dialog on the live image, PDF in speaking order; (3) RV-001 and RV-002.

## Review Record

### Scope and Evidence

* Task ID: capstone-product-argument-v3
* Review date: 2026-12-03
* Review scope: full task (v3 brief, physical placement correction, delivered deck, script, runbook, change log)
* Assessed boundary: the brief's six changes, constraints, deliverables and nine-item acceptance check, compared with the delivered PPTX, docs/capstone/source/slides.json, docs/capstone/pitch/speaker-script.md, docs/capstone/demo/runbook.md and docs/capstone/source/review-2026-12-03.md at commit 31271f4
* Review depth and provenance: standard; default
* Candidate identity: capstone-product-argument-v3, branch docs/capstone-product-argument, local head 31271f44cb8906a88c0fa711d7eb496211ca55f6 (remote 73bbfb6d6c510b50f2fe59594971b5bdd0e52189)
* Review execution: Complete
* Helper use: none; the comparison was direct against the delivered files
* Plan: none (ad-hoc owner brief)
* Plan critique: skipped
* Changes: none; docs/capstone/source/review-2026-12-03.md serves as the change log with the old-to-new page map
* Other evidence considered: brief attachment "Pasted text #1.txt" (v3), two earlier independent reviews (final verdict clean at 41cdbee), runbook, infra/main.bicep

### Opening Review State

* Interpreted review goal: Check that the work follows the v3 brief as specified, with the two new pages in the specified positions.
* Review scope: full task
* Evidence readiness: brief, diff and delivered files available; no plan or changes record
* Acceptance basis: the brief's acceptance check and constraints
* First comparison boundary: placement, route, acceptance items, defect fixes, appendix additions, Q&A index
* Active read-only boundaries: this record and the evidence only
* Authority: the review parent compares evidence and writes findings; final outcome, route dispositions and continuation are recorded in Parent Decision Record
* Initial blockers: none

### Acceptance and Change Coverage

| Requirement or scope | Implementation and validation evidence | Assessment | Finding or rationale |
|----------------------|----------------------------------------|------------|----------------------|
| New A "Who we built for" after slide 4, before the options copy | Page 5 (S24); options copy page 6 (S26); Test-DeckInsertion | Met | Placement corrected in 31271f4 |
| New B "One question, end to end" directly after the demo, before slide 15 | Page 30 (S25) after demo page 29, before page 15 in the route | Met | Route order S22+demo, S25, S13 |
| Persona rows for AI does and Decides; Asks reused in demo; resident is a Tebay Drive household, Flat 1 versus Flat 3 | Page 5; runbook persona cues; tests on persona and demo consistency | Met | Synthetic names allowed by owner answer |
| Eight numbered steps, tinted boundaries, status chips | Page 30 text and chips IMPLEMENTED, CONFIGURED, DESIGNED | Met with gap | RV-001 (step 5 names no model) |
| Slides 18 to 20 remain in the appendix | Pages 20 to 22 unchanged | Met | Model text there is RV-001 |
| Per-home headline, illustrative, range beneath, 4 to 6 claims line kept | Page 24 | Met | 0.61 versus 0.62 explained above |
| Chip-free copies of 29 and 56, originals untouched | Pages 6, 24; appendix originals keep chips | Met | Scan found no chips on spoken pages |
| Defects 2 to 4: eyebrow, fragments, one clock, GBP notes | Page 29 eyebrow; builder cleanup; Update-PitchNotes; tests | Met | Notes single clock and GBP checked by test |
| Defect 5: placeholders visible and listed | Pages 24 and 28; open-items list in review-2026-12-03.md | Met | No values invented |
| Resilience table and optional how-built page; both in Q&A index | Pages 61, 62; index page 32 with links | Met | Statuses from IaC; restore drill stated as not done |
| Optional panellist beat with preflight and fallback line | Runbook | Met | Preflight not run (owner item) |
| Route at most 13:00 with at least 2:00 Q&A | 730 s spoken, 50 s buffer, 120 s reserve, 900 s slot | Met | Timings are targets until rehearsed (RV-002) |
| Keep palette, fonts, frame; edit the existing deck | Baseline designs retained; text copies keep baseline shapes | Met | |
| Keep appendix page numbers stable | Pages moved; index and references remapped | Justified divergence | Conflicts with the placement requirement; see What You May Not Know |
| No CareNova content; no demo-environment change | Scan; no deployment, role or spending change | Met | |
| Change log old to new and open-items list | review-2026-12-03.md | Met | |
| Owner instruction: keep visuals, avoid text walls | Baseline backgrounds and graphics on restored pages; cover shortened | Met with note | RV-002 |

### Critique and Follow-Up Assessment

* Latest critique dispositions: critique skipped; two independent reviews of earlier heads found five issues, all fixed
* Material revisions: the placement refactor (31271f4) postdates the last independent review of the earlier head; its delta was verified here by a page-by-page text comparison
* Dependent-work pause assessment: no early resumption
* Justification assessment: the page-stability divergence is supported by the brief's own placement requirement

| Follow-up item | Why outside immediate scope | Owner or next action | Assessment and route |
|----------------|-----------------------------|----------------------|----------------------|
| Push, PR body, hosted checks | Needs the owner's push authorization already given; not part of review | Delivery session | Distinct follow-up |
| Rehearsal, preflight, pilot values | Owner decisions | Owner | Distinct follow-up |

### Reviewer Self-Check

* [x] Every supplied requirement, acceptance criterion, validation result, blocker and follow-up has an assessment or explicit gap.
* [x] Findings are evidence-grounded, severity-graded, and use stable RV IDs with expected and observed behavior, a resolution condition and one route each.
* [x] Execution status, assessed outcome, validation coverage, limitations and routes are consistent.
* [x] The summary is scoped and advisory; coverage separates demonstrated gaps from unassessed behavior.
* [x] Standard depth: material boundary covered once without cosmetic feedback.
* [x] The review mutated no source, plan or changes record, wrote only this record, and executed no validation.
* Checked boundary: brief requirements, constraints, deliverables, acceptance check, placement, remapping, route timing
* Missing or limited evidence: no plan or changes record; no rehearsal, projector or screen-reader evidence; hosted checks for the local head not observed; saved-document dialog on the deployed image unverified
