<!-- markdownlint-disable-file -->
# RPI Plan Critique: Capstone deck model wording, evals explanation and persona visuals

## Metadata

* Task ID: capstone-models-evals-personas
* Critique date: 2026-12-03
* Plan: .copilot-tracking/plans/2026-12-03/capstone-models-evals-personas-plan.md
* Critique execution: Complete
* Critique depth: standard
* Depth provenance: default
* Critique type: initial
* Earlier critique: not applicable

## Inputs and Criterion Boundary

* Task context and caller requirements: owner direction in the plan's Confirmed User Direction; FR-001 to FR-008, NFR-001 to NFR-004
* Research and evidence considered: .copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md; docs/capstone/source/slides.json; tools/capstone/Invoke-Capstone.ps1; docs/capstone/demo/runbook.md; docs/case_study_48_original.md; docs/case_study_48_addendum.md
* Decisions, dependencies, task Goals, and task Requirements considered: plan decisions D1 to D6, phase and task dependencies, task Requirements
* Assessment boundary: the plan and the files named in its References; no deployment, rehearsal or render evidence exists yet

## Lens Assessments

| Lens          | Scope      | Reasoning effort and source | Status   | Candidates |
|---------------|------------|-----------------------------|----------|------------|
| Coverage      | whole plan | low (selected)              | Complete | 3 adopted (PC-011, PC-014); 0 rejected |
| Evidence      | whole plan | medium (selected)           | Complete | 10 candidates: 8 adopted (PC-004, PC-005, PC-006, PC-007, PC-010, PC-012 merged); 2 partly rejected: "Fluent 2 is not owner-selected" is contradicted by the repository instructions, which say "owner-selected Fluent 2 design system" |
| Executability | whole plan | medium (selected)           | Complete | 10 candidates: 8 adopted (PC-001, PC-002, PC-003, PC-006, PC-013, PC-014); C5 downgraded: the native render ran earlier in this session through the Windows PowerPoint helper |
| Risk          | whole plan | medium (selected)           | Complete | 6 candidates: 6 adopted (PC-003, PC-006, PC-008, PC-009, PC-010, PC-011) |

## Coverage Assessment

| Requirement, research, phase, or task ID | Coverage | Evidence or concern |
|------------------------------------------|----------|---------------------|
| FR-001 to FR-007, NFR-002 to NFR-004 | Covered | Each is cited by at least one task |
| NFR-001 | Partial | Acceptance search for tenant domain and object ID has no owning task (PC-011) |
| FR-008 | Partial | Verified only by a manual sweep; no test (PC-011) |
| FR-005 | Partial | Builder rejects a 20 s buffer and a 64-page manifest until guards change (PC-001) |
| P05-T01 | Partial | Remap and Test-DeckInsertion hard-codes unscoped (PC-002) |
| P04-T01, P04-T02 | Partial | Evals claims exceed the guide's evidence (PC-004) |

## Verdict

* Verdict: Revise
* Rationale: Two High findings show the build would fail before verification, and several claims on the new evals slides go beyond what the committed guide supports. All are direct planner corrections; none needs an owner decision.

## Findings

<!-- rpi:critique id=PC-001 -->
### PC-001 [High]: Builder validators reject a 64-page deck with two mid-deck insertions and a 20 s buffer

* Related IDs: P05-T01, FR-005, P04-T02
* Evidence: tools/capstone/Invoke-Capstone.ps1 line 101 (`$Count -notin @(56, 62)`), line 105 (single insertion `S11A`, part 55), line 195 (`buffer_seconds -notin @(30, 50)`); `Test-DeckCandidate` native action-count comparison
* Concern: the build throws before verification. The plan re-runs guards but names no task that changes them.
* Impact: P05 cannot complete as written.
* Smallest useful change: add a task before the insertion that allows 64 slides, 20 s buffer and the new parts (63 and 64) in the allowlists, declares QX and B31 navigation exceptions, and has a test.
* Action owner: planning_parent
* Exact resolving evidence: Build and Verify succeed on 64 slides; unit test for the validators
* Decision route: direct planner correction

<!-- rpi:critique id=PC-002 -->
### PC-002 [High]: Remap mapper and Test-DeckInsertion data are tied to the previous layout

* Related IDs: P05-T01, P05-T02
* Evidence: `Get-BaselinePhysicalMap` and `Update-BaselineNavigationNumbers` in tools/capstone/Invoke-Capstone.ps1; tools/capstone/Test-DeckInsertion.ps1 literal page numbers, index-jump parts and navigation strings
* Concern: pages 31 to 62 move by one; the mapper has no entry for the current physical pages 55 to 62, and the guard asserts fixed page values.
* Impact: wrong references or a guard that passes for the wrong reason.
* Smallest useful change: specify a current-physical to new-physical map (31 to 62 become 32 to 63; S28 is 31, B31 is 64), apply it to the manifest, catalog `slides`, QX rows and current docs, and update each Test-DeckInsertion expectation by name.
* Action owner: planning_parent
* Exact resolving evidence: guard output with new expectations; a test that every code in the manifest equals its page in the deck
* Decision route: direct planner correction

<!-- rpi:critique id=PC-003 -->
### PC-003 [Medium]: The native render gate has no named host or blocked path

* Related IDs: P05-T03, NFR-002
* Evidence: `Export-NativeDeck` requires Windows PowerPoint COM; the session helper `render-native.sh` worked earlier in this session
* Concern: the plan says "the session helper" without naming it and gives no path if it fails.
* Impact: the render criterion could be silently skipped.
* Smallest useful change: name the helper and Windows interop path, and record NFR-002's render criterion as not met if it cannot run.
* Action owner: planning_parent
* Exact resolving evidence: render directory with 64 PNGs or a recorded gap
* Decision route: direct planner correction

<!-- rpi:critique id=PC-004 -->
### PC-004 [Medium]: Evals claims exceed what the committed guide supports

* Related IDs: P04-T01, P04-T02, FR-003, FR-004, NFR-003
* Evidence: src/agents/evals/staff-grounding-guide.md `Rubric iteration runs (2026-12-02)` (run 1 and run 7 receipts "incomplete submissions and were not scored", receipts outside the repository, 21/30 at run 7), lines 157 to 161 (Evals API shutdown 2026-11-30, `gpt-6.2-sol` not on the Learn judge table), line 258 (expert review unperformed), line 474 (hosted judging opt-in); result files `staff_grounding_*_v1.json`
* Concern: (a) "stronger model" and "a person reads every failure" have no source; (b) 21 of 30 has no committed file and the guide contradicts itself on run 7; (c) the guide lists more committed six-case runs than the plan names; (d) the answer source differs by run; (e) "so assessment and funding stay at level 2" is an inference the evidence does not record.
* Impact: a panel member can challenge the slide with the repository's own guide.
* Smallest useful change: say "a separate judge model"; say "people read the results and decide; a score is not acceptance"; show the 21 of 30 as "rubric edited seven times on one corpus; receipts outside the repository; guide records run 7 as incomplete" and treat it as an open item; list every committed six-case run by file with counts; state the answer source per run; add judge-table caveat, Evals API deprecation and recheck, opt-in hosting and unperformed expert review to the limits strip; reword the bottom line to "the measured results do not yet support raising autonomy".
* Action owner: planning_parent
* Exact resolving evidence: updated P04-T01 and P04-T02 text; B31 rows each tied to a committed file
* Decision route: direct planner correction

<!-- rpi:critique id=PC-005 -->
### PC-005 [Medium]: The "April 2030" date in the objective is not traced

* Related IDs: P03-T03, FR-008
* Evidence: docs/case_study_48_original.md says "by 2030"; docs/case_study_48_addendum.md lines 1962 to 1972 give the final SRS MEES policy (1 April 2026) with one qualifying metric by 1 April 2030, not yet an in-force duty
* Concern: the plan cites the case study and addendum but not the line that supports April 2030.
* Impact: the headline date looks unsourced.
* Smallest useful change: cite the addendum "Why Now" passage in P03-T03 and the notes; keep "April 2030" as the planning window end and say the case study's own wording is "by 2030" and that no in-force duty exists yet.
* Action owner: planning_parent
* Exact resolving evidence: notes and source line citing the passage
* Decision route: direct planner correction

<!-- rpi:critique id=PC-006 -->
### PC-006 [Medium]: Portrait provenance is asserted, not verified

* Related IDs: P01-T01, P02-T01, NFR-001
* Evidence: research C12 records only that a photo is retrievable
* Concern: the plan writes "sample profile photo of a fictional user". Nothing verifies that, and the staging path of the fetched file is not recorded.
* Impact: the deck would make an unverified claim about a named account's photo.
* Smallest useful change: record "profile photo of the tenant demo account named Aadi Kapoor; origin not independently verified; use directed by the owner on 2026-12-03"; keep the persona itself labelled synthetic; add an owner open item; stage the fetch in the repository assets with its command and hash.
* Action owner: planning_parent
* Exact resolving evidence: catalog entry text; open item in the review document
* Decision route: direct planner correction

<!-- rpi:critique id=PC-007 -->
### PC-007 [Medium]: Icon licence is not yet evidenced

* Related IDs: P01-T01, D3, NFR-001
* Evidence: research has no web evidence for the Fluent licence; the "owner-selected Fluent 2" claim is supported by the repository instructions
* Concern: the MIT claim is unverified.
* Impact: NFR-001 depends on it.
* Smallest useful change: fetch the repository LICENSE and record its text hash and URL in the catalog before use.
* Action owner: planning_parent
* Exact resolving evidence: catalog `licence_source` with retrieval date
* Decision route: direct planner correction

<!-- rpi:critique id=PC-008 -->
### PC-008 [Medium]: Resident model binding and confidence overstated

* Related IDs: P03-T01, P03-T02, FR-002
* Evidence: research Medium confidence on the resident binding
* Concern: the plan states the resident model as fact and rates all facts High.
* Impact: an on-stage challenge.
* Smallest useful change: attribute the resident binding to the runbook and the `resident-mini` deployment; correct the confidence line.
* Action owner: planning_parent
* Exact resolving evidence: wording in notes and runbook table
* Decision route: direct planner correction

<!-- rpi:critique id=PC-009 -->
### PC-009 [Medium]: Showing a weak score to a CxO panel is recorded as an agent decision

* Related IDs: P04-T01, D5
* Evidence: the 1 to 3 of 6 results; the deck's honesty-label constraint; the owner asked to show "how we know if the agents are providing the right answers"
* Concern: the owner did not name the numbers.
* Impact: reputational, externally visible.
* Smallest useful change: keep the numbers (honest labelling is a standing constraint) but add an owner open item to confirm, with a one-line fallback that hides the results strip.
* Action owner: user
* Exact resolving evidence: open item in the review document
* Decision route: accepted with residual risk; owner confirms at review

<!-- rpi:critique id=PC-010 -->
### PC-010 [Medium]: Timing basis differs from the research and has no measurable gate

* Related IDs: P04-T01, D2, FR-005
* Evidence: research D5 (35 s, 12:45) versus plan (30 s, 12:40); no task checks timing
* Concern: the changed decision is unrecorded and nothing measures it.
* Impact: the 2:00 reserve could erode.
* Smallest useful change: record that the plan supersedes research D5 because the slide follows the demo and page 5 keeps 40 s; add a word-count gate in P05-T03 (about 2.5 words a second: S24 at most 100 words, S28 at most 75) and name the beat to trim if the owner's rehearsal runs over.
* Action owner: planning_parent
* Exact resolving evidence: word counts from the script
* Decision route: direct planner correction

<!-- rpi:critique id=PC-011 -->
### PC-011 [Medium]: NFR-001 and FR-008 have no owning check

* Related IDs: NFR-001, FR-008, P05-T02, P05-T03
* Evidence: plan Non-Functional Requirements and P05 tasks
* Concern: neither acceptance condition is checked by a task.
* Impact: the requirement could pass unproven.
* Smallest useful change: add a test that fails when "forecast" labels the EPC C objective on pages 7 and 8, notes or current docs; add the tenant-domain and object-ID search and the catalog hash check to P05-T03.
* Action owner: planning_parent
* Exact resolving evidence: test name and search output in the changes record
* Decision route: direct planner correction

<!-- rpi:critique id=PC-012 -->
### PC-012 [Medium]: Persona draft copy exceeds its own budget and the budget has no counting rule

* Related IDs: P02-T01, FR-001, NFR-004
* Evidence: the draft copy block is about 165 words against 130 and 110
* Concern: two budgets, no rule, a draft that misses both.
* Impact: the text wall the owner wants gone.
* Smallest useful change: one budget, at most 130 visible words counting every text box including labels and the footer, enforced by a test; trim the draft to meet it.
* Action owner: planning_parent
* Exact resolving evidence: word count from the delivered PPTX
* Decision route: direct planner correction

<!-- rpi:critique id=PC-013 -->
### PC-013 [Medium]: No mechanism for removing the five disc shapes

* Related IDs: P02-T01, P01-T02
* Evidence: `Add-DeckImage` only appends pictures; record `S24` is a native page whose `elements` include the `disc-*` ellipses
* Concern: the plan does not say how the discs are removed.
* Impact: a picture on top of an initials disc.
* Smallest useful change: remove the five `disc-*` elements from the manifest and add `images` entries; map each asset to physical page 5 in the catalog.
* Action owner: planning_parent
* Exact resolving evidence: no `Story-5-disc-*` shape in the built page
* Decision route: direct planner correction

<!-- rpi:critique id=PC-014 -->
### PC-014 [Low]: Demonstrated numeric errors

* Related IDs: What You May Not Know, Risks, D5 in research
* Evidence: pages 31 to 62 are 32 pages, not 33; research D5 cites 12:45 and a 15 s buffer while the plan route is 12:40 and 20 s
* Concern: wrong counts.
* Impact: minor.
* Smallest useful change: correct to 32 and mark research D5 superseded by plan D2.
* Action owner: planning_parent
* Exact resolving evidence: plan text
* Decision route: direct planner correction

## Strengths and Residual Risk

* Every FR and NFR is cited by a task and the dependency order is sound.
* Live Azure access stays read-only and no deployment, role, network or spending change is planned.
* Residual risk accepted: PC-009 (owner confirms showing the weak score) and the 20 s buffer pending rehearsal.

## Questions or Blocking Evidence Gaps

* None that block implementation.

## Limitations

* The executability and evidence lenses did not read `slides.json` or the runbook; findings on slide-level content rest on the plan and the builder code.
* No render, rehearsal or live check exists yet.

## Recommended Next Action

* Highest-impact finding: PC-001
* Action owner: planning_parent
* Smallest next action: revise the plan as dispositioned and start P01
* User response required: no
