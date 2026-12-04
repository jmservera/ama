<!-- markdownlint-disable-file -->
# RPI Plan: Capstone deck model wording, evals explanation and persona visuals

## Task Metadata

* Task ID: capstone-models-evals-personas
* Task slug: capstone-models-evals-personas
* Plan date: 2026-12-03

## Executive Summary

* Bottom line: Change the capstone deck in five ways. (0) Relabel pages 7 and 8: "every home at EPC C by April 2030" is Zava's objective, not a forecast; the forecast is the 15,600-home workload and the chart line is the target path. (1) Name the models that are actually deployed. (2) Add one spoken slide and one appendix page that show how the team measures whether the agents answer correctly, with GPT-6.2 shown only as the evaluation judge. (3) Trim the persona page and give it a portrait of Aadi Kapoor and four icons in place of initials. (4) Re-run the builder, regenerate the PPTX, PDF, script and Q&A, and record the new page map.
* Why this matters: A CTO can check the model list against Azure in minutes, and the evals slide answers "how do you know the agents are right?" with an honest score that supports the autonomy argument. The persona page is the first content slide the CxOs read and must not be a text wall.
* Planning result: Complete; ready for implementation.
* Confidence and uncertainty: High on staff and decision model bindings (live Azure) and on the eval counts in committed files; Medium on the resident binding (runbook and deployment name) and on the portrait's origin. Medium on slide fit until the native render runs. The 20 s route buffer is thin and needs one rehearsal.

### What You May Not Know

* "Forecast" is wrong for the objective. The case study states the aim as a plan and says the 2030 standard is only proposed; the statistical forecast is 26 percent of 60,000, or about 15,600 homes. Pages 7 and 8 are off the spoken route, but a CxO who opens them in the PDF reads the wrong claim.
* The spoken route rises from 730 s to 760 s (12:40). The 2:00 reserve holds; the buffer falls from 50 s to 20 s.
* The evals slide must show two score types (21 of 30 tuning fit; 1 to 3 of 6 on baseline questions) and label them, or a CxO will read 21 of 30 as quality.
* Adding a page after page 30 moves 32 later pages by one. The Q&A index and every current doc reference are remapped again, as in the last placement fix.
* The builder's validators accept only 56 or 62 slides, one mid-deck insertion and a 30 or 50 s buffer, and the insertion guard hard-codes page numbers. P05-T01 changes these first, with a test; without it the build fails before verification.
* The builder only accepts additional media named `roadmap-*` or `journey-*` and only places rectangles. P01 extends it for persona media, with the same hash and alt-text guards.
* The committed eval guide limits what the evals slide may claim: the Evals API is deprecated, `gpt-6.2-sol` is not on the Learn judge table, hosted judging is opt-in, expert review is unperformed, and the guide records the 21 of 30 run as an incomplete submission with receipts kept outside the repository. The slide says only what that evidence supports.
* The portrait is the profile photo of the tenant demo account named Aadi Kapoor. Its origin is not independently verified; the owner directed its use.
* `gpt-5.4-mini` is deployed with no use found. It stays off every slide.

## Phase Checklist

### After

```mermaid
flowchart LR
    accTitle: After: model truth, evals pages and persona visuals flow from the manifest to the deck
    accDescr: The manifest and asset catalog feed the builder, which produces the deck, script and Q&A; the runbook and tests check them.
    subgraph src["`<code>docs/capstone/source</code>`"]
        man["`**slides.json**
        persona page trimmed, model wording, evals pages
        changed · P02 P03 P04`"]
        cat["`**assets/catalog.json**
        portrait and icons with provenance
        changed · P01`"]
    end
    subgraph tools["`<code>tools/capstone</code>`"]
        bld["`**Invoke-Capstone.ps1**
        persona media and round crop
        changed · P01 P05`"]
        tst["`**test_capstone_pitch_docs.py**
        persona, model and evals checks
        changed · P05`"]
    end
    subgraph demo["`<code>docs/capstone/demo</code>`"]
        run["`**runbook.md**
        models table, evals beat, clocks
        changed · P03 P04 P05`"]
    end
    subgraph out["`<code>docs/capstone/deck and pitch</code>`"]
        deck["`**PPTX, PDF, script, Q&A**
        regenerated, 64 pages
        changed · P05`"]
    end
    bld -->|reads| man
    bld -->|reads| cat
    bld -->|writes| deck
    tst -->|checks| deck
    tst -->|checks| run
    classDef changed stroke-width:3px
    class man,cat,bld,tst,run,deck changed
```

Key: arrows point from a part to what it uses; thick border, changed; each tag names the phases that make the change.

`Invoke-Capstone.ps1` (P01, P05) reads the manifest and catalog (P01 to P04) and writes the regenerated deck and pitch files (P05); the tests (P05) check the deck and the runbook (P03 to P05).

<!-- rpi:phase id=P01 -->
### [x] P01: Persona media support in the builder

Goals:
* The builder can place a circular portrait and four icons on a native page from catalogued, hash-checked, alt-texted assets, so the persona page can use pictures without weakening the deck's media guards.

Dependencies:
* None

Changes in the map: `assets/catalog.json` gains five assets; `Invoke-Capstone.ps1` accepts the new media names and an ellipse crop.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Prepare the portrait and icons with provenance

Goals:
* Five square PNGs exist in `docs/capstone/source/assets/` with recorded source, licence and hash: Aadi Kapoor's portrait and four Fluent regular icons (Building Bank, Home, Wrench, Shield Checkmark) recoloured to the deck's dark green `173F35`.

Requirements:
* NFR-001
* FR-001

Details:
* Portrait: Graph `photos/240x240/$value` for the tenant account named Aadi Kapoor. Re-fetch with `az rest` into `docs/capstone/source/assets/personas/`, convert to PNG and hash it. Record "profile photo of the tenant demo account named Aadi Kapoor, retrieved 2026-12-03; origin not independently verified; use directed by the owner". The persona stays labelled synthetic. Never record or show the sign-in address or object ID.
* Icons: raw SVGs from `microsoft/fluentui-system-icons`; fetch the repository `LICENSE` first and record its URL, retrieval date and hash as `licence_source` in the catalog before any icon is used. Recolour the fill, render with headless Chromium at 4x, save PNG plus the source SVG with its hash, as the existing `cxo-architecture` entry does. Confirm each icon name exists before use; choose the nearest Fluent name if one differs. The Fluent 2 design system is owner-selected in the repository instructions.
* Reviewers and sponsor icons must read at 0.56 inch; check at render.

References:
* [.copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md](../../research/2026-12-03/capstone-models-evals-personas-research.md): C12, C13
* [docs/capstone/source/assets/catalog.json](../../../docs/capstone/source/assets/catalog.json): `additional_media` entry shape

Dependencies:
* None

<!-- rpi:task id=P01-T02 -->
#### [x] P01-T02: Extend the builder for persona media

Goals:
* A manifest `images` entry can request an ellipse crop, and the builder, verifier and guards accept `persona-*` and `icon-*` media parts.

Requirements:
* NFR-001
* NFR-002

Details:
* `Invoke-Capstone.ps1`: widen the part regex in the additional-media check (about line 904) to `(roadmap|journey|persona|icon)-...\.png`; add an optional `geometry` to `Add-DeckImage` that sets `a:prstGeom prst="ellipse"` on the picture; keep the bounds, alt text, hash and usage-mapping guards. The `Image.box` minimum of 0.5 inch from the left edge is preserved; the persona grid starts at 0.6.
* Name the picture shapes `Story-5-pic-*` so the audit and the speaker-script exporters can identify them.
* Keep the shape-name audit and `Test-NativeShapes.ps1` green; extend them only if they reject pictures on native pages.

References:
* [tools/capstone/Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1): `Add-DeckImage`, additional-media check
* [tools/capstone/Test-NativeShapes.ps1](../../../tools/capstone/Test-NativeShapes.ps1)

Dependencies:
* P01-T01

<!-- rpi:phase id=P02 -->
### [x] P02: Persona page: fewer words, real faces and icons

Goals:
* The first content slide communicates "five people, each with a question, a benefit, an AI role and a decision they keep" at a glance, in under 130 visible words, with Aadi Kapoor's portrait and relevant icons.

Dependencies:
* P01

Changes in the map: `slides.json` record `S24` is rewritten; its five disc text boxes become pictures.

<!-- rpi:task id=P02-T01 -->
#### [x] P02-T01: Trim the text and swap discs for pictures

Goals:
* Page 5 keeps five columns and four rows (Asks, Gets, AI does, Decides) with shorter cells, Aadi's circular portrait, four icons on tinted circles, and one calm footer.

Requirements:
* FR-001
* NFR-004
* NFR-001

Details:
* One budget: at most 130 visible words, counting every text box on the page including row labels, the title and the footer (from 206). The test in P05-T03 enforces it. Draft copy (about 120 words; trim further at render if it does not fit, keep the meaning):
  * Sponsor, Exec Director of Assets. Asks: "Which homes block 88 a week?" Gets: "Portfolio view, down to the home". AI: "Nothing". Decides: "Funding, pilot go / no-go".
  * Aadi Kapoor, Case owner. Asks: "What's missing, and is it mine?" Gets: "Ranked queue, 133 open cases". AI: "Gap check, cited law, draft requests". Decides: "Every next action".
  * A Tebay Drive household, Resident. Asks: "What happens next? Can I change my mind?" Gets: "Status and next steps". AI: "Own-case summary, with permission". Decides: "AI use, sensors, works consent".
  * Northern Facade Systems, Contractor. Asks: "What do I need before I visit?" Gets: "Read-only job pack". AI: "Nothing". Decides: "Nothing in the system".
  * Quality and Finance, Reviewers. Asks: "Is the evidence good enough?" Gets: "Evidence linked to sources". AI: "Raises flags; never accepts". Decides: "Acceptance, grant submission".
  * Footer: "Synthetic persona fixtures. The resident is not the demo case."
* Removal mechanism: `S24` is a native page; delete the five `disc-*` elements from its `elements` and add `images` entries (`geometry: ellipse` for the portrait, with the tinted ellipse kept as a native element behind each icon). Map each asset to physical page 5 in the catalog `slides`. The built page must contain no `Story-5-disc-*` shape.
* Keep the amber Decides row so "people decide" stays visible.
* The speaker line drops to about 85 words for the 40 s slot; the persona Asks lines still feed the demo beats unchanged.
* Alt text: "Portrait of Aadi Kapoor, a synthetic case owner" and "Icon: bank building, sponsor" and so on.
* Disclose on the page or notes that the portrait is a demo-tenant sample for a fictional user.

References:
* [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json): record `S24`
* [docs/capstone/demo/runbook.md](../../../docs/capstone/demo/runbook.md): persona cues in Executive Hook

Dependencies:
* P01-T02

<!-- rpi:phase id=P03 -->
### [x] P03: Wording tells the truth: models, and objective versus forecast

Goals:
* Every model named in the deck, notes, script and runbook matches the live deployments, and GPT-6.2 appears only as the evaluation judge.
* Pages 7 and 8 call Zava's EPC C aim an objective, call only the 15,600-home workload a forecast, and call the cumulative line and 88 a week a target path and KPI.

Dependencies:
* None

Changes in the map: `slides.json` model text on three appendix architecture pages and the traced-question page, and labels and notes on `S05` (pages 7 and 8); `runbook.md` gets a models table.

<!-- rpi:task id=P03-T01 -->
#### [x] P03-T01: Correct the architecture and traced-question pages

Goals:
* Pages 20 to 22 and page 30 name the staff, resident and decision models truthfully, and keep the caveat that configuration does not prove the model used in a given turn.

Requirements:
* FR-002
* NFR-003

Details:
* Replace "gpt-4.1-mini · gpt-4.1" on the three appendix architecture pages with a short, fitting form such as "GPT-4.1 nano · mini · Decision 1.1"; confirm which of the three each box depicts before choosing. If it will not fit, use two lines.
* Page 30 step 5: "Model drafts the answer", caption "GPT-4.1 nano for staff; finite limits; the answer shows its model label". Keep the chip as configured.
* Search the manifest, notes and Q&A for other model claims ("GPT-4.1 family", "capable", "strong") and align any that conflict with the deployment list; keep the historical PR 68 mini note as dated history.
* Do not name `gpt-5.4-mini`.
* Attribute the resident binding to the runbook and the `resident-mini` deployment ("per the runbook"); the resident app exposes no model variable, so say so in the notes. Staff and decision bindings were read live from Azure on 2026-12-03.

References:
* [.copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md](../../research/2026-12-03/capstone-models-evals-personas-research.md): Deployed models, C1 to C7

Dependencies:
* None

<!-- rpi:task id=P03-T02 -->
#### [x] P03-T02: Add a models-in-use table to the runbook

Goals:
* The runbook states which deployment serves which feature and that GPT-6.2 is the evaluation judge only, with the date and command that proved it.

Requirements:
* FR-002
* FR-006

Details:
* Add the five-deployment table (including "no use found" for `gpt-5.4-mini`) near the existing lines about employee and resident aliases; cite the read-only Azure commands and 2026-12-03.
* Update demo narration that names a model.

References:
* [docs/capstone/demo/runbook.md](../../../docs/capstone/demo/runbook.md): lines about employee generative aliases and the evidence table

Dependencies:
* None

<!-- rpi:task id=P03-T03 -->
#### [x] P03-T03: Relabel the objective, the forecast and the target path on pages 7 and 8

Goals:
* A reader of pages 7 and 8 sees an objective (every home at EPC C by April 2030, proposed standard), a forecast (about 15,600 homes need work) and a target path (the pace the objective requires, 88 a week), each with its own label.

Requirements:
* FR-008
* NFR-003

Details:
* Both pages: eyebrow "ACT 1 · THE OBJECTIVE"; title "Objective: every Zava home at EPC C by April 2030."; chart tag "FORECAST" becomes "TARGET PATH". Keep the chart, the 15,600 end label and 88 a week.
* Page 7 source line: lead with "Objective set by Zava. The 15,600-home workload is a forecast (26% of 60,000). 2030 standard proposed, not law." then the existing sources, shortened to fit the one-line box.
* Page 8 sub line: "Workload forecast: 15,600 homes below EPC C; assumed price (23 Oct 2026). Grant subject to eligibility, allocation, award and claim."
* Notes of both builds: first line "Objective: ..."; the SAY paragraph says the objective is Zava's own and the standard is proposed; the forecast is the assumed 26 percent share of the fictional 60,000 stock; the chart is the required pace over 41 months, a target path and KPI, not a prediction of delivery. Replace the line "Test the constraints before calling it a forecast" and the EVIDENCE sentence that reads the chart labels as a forecast.
* Sweep: the manifest `title` fields and cross-references that quote the old title (records `S05`, index and topic labels), the runbook, READMEs, the review document, and the generated script and Q&A (they regenerate). Leave historic reviews and `history/` unchanged. Pages 2, 4, 28 use "target" for the KPI and need no change.
* Date source: the case study says "by 2030". "April 2030" is the planning window end, set on the first qualifying metric of the final SRS MEES policy (published 1 April 2026; `docs/case_study_48_addendum.md`, "Why Now") which is not yet an in-force landlord duty. Cite that passage in the notes and the source line; do not imply the duty is in force.
* Voice: plain, active, no hedging pile-up.

References:
* [docs/case_study_48_original.md](../../../docs/case_study_48_original.md): executive summary, regulatory context
* [docs/case_study_48_addendum.md](../../../docs/case_study_48_addendum.md): clarified objective, provisional sector baseline
* [.copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md](../../research/2026-12-03/capstone-models-evals-personas-research.md): finding on objective versus forecast, C16 to C18

Dependencies:
* None

<!-- rpi:phase id=P04 -->
### [x] P04: Evals: how we know the answers are right

Goals:
* A CxO sees in 30 seconds that answer quality is measured by a separate judge model against a rubric, that a person reads the failures, and that today's score is why autonomy stays earned.

Dependencies:
* P03

Changes in the map: `slides.json` gains two records and route and index entries; `runbook.md` gains an evals beat.

<!-- rpi:task id=P04-T01 -->
#### [x] P04-T01: Add the spoken evals slide `S28`

Goals:
* A new native page directly after the traced-question page shows a four-step flow (reference questions, assistant answers, a separate judge model scores them, people read the results and decide) and labelled results, with one bottom-line sentence the evidence supports.

Requirements:
* FR-003
* FR-005
* NFR-003
* NFR-004

Details:
* Audience strategy: Scientist and Sergeant first. Lead with the claim, then the method, then the number, then the implication. Evangelists get the picture; Therapists get "people read the results and decide".
* Draft copy: eyebrow "ZAVA FORWARD / THE PRODUCT, MEASURED"; title "We measure whether the answers are right"; steps "30 reference questions" (synthetic, AI-generated, not expert-reviewed) / "The assistant answers" (GPT-4.1 nano, as in the app, for the baseline questions) / "A separate judge scores them" (GPT-6.2, evaluation only, never in the product; 7 yes-or-no checks, all must pass) / "People read the results and decide" (a score is not acceptance). Results strip: "Baseline questions, 6 asked: 1 to 3 pass across the committed runs" and "Rubric edited seven times on one 30-case corpus: 2 to 21 pass. Tuning, not quality". Bottom line: "The measured results do not yet support raising autonomy."
* Claims are limited to the committed guide: do not say "stronger", "every failure" or that assessment and funding stay at level 2 because of the score; the level-2 link stays on page 19. State per result which answers were judged (saved nano outputs for the six baseline questions; the tuning corpus answer source is not stated in the guide).
* Keep it to about 100 visible words; use the persona icon style for the step markers (reuse the icons or native numbered discs).
* Speech at most 75 words for 30 s. Add to the custom show after `S25` with 30 s; total 760 s, buffer 20 s, reserve 120 s. This supersedes the research D5 proposal (35 s, buffer 15 s): the slide follows the demo, so no demo clock moves, and page 5 keeps its 40 s with fewer words.
* Status chips: the harness is implemented; hosted judging is opt-in and run on demand; no claim that evals run on every release.
* Section "5 · The plan" if the traced page is there; otherwise follow `S25`.
* Notes follow the VISUAL READING, BOUNDARY, SOURCES pattern; counts only, never percentages of quality. Fallback line if the owner prefers not to show scores on a spoken page: hide the results strip (one element group) and keep the method row; the owner confirms at review.

References:
* [src/agents/evals/staff-grounding-guide.md](../../../src/agents/evals/staff-grounding-guide.md): scope, checks, rubric
* [docs/reference/research/issue-2741-live-verify-2026-12-03.md](../../../docs/reference/research/issue-2741-live-verify-2026-12-03.md): live rerun and qualifications

Dependencies:
* P03-T01

<!-- rpi:task id=P04-T02 -->
#### [x] P04-T02: Add the appendix results page `B31` and index it

Goals:
* A CTO can open one appendix page showing each eval run, what it judged, its result, which dimensions failed and the limits, and reach it from the Q&A index.

Requirements:
* FR-004
* NFR-003

Details:
* One row per committed six-case run, each tied to its file: `staff_grounding_answer_quality_v1.json`, `staff_grounding_contract_reassessment_v1.json`, `staff_grounding_typed_evidence_v1.json`, `staff_grounding_typed_reassessment_v1.json`, `staff_grounding_model_pilot_v1.json` and `staff_grounding_calibration_v3.json`, plus the 3 December live rerun from the live-verify note. Read counts, judge, deployment and failed dimensions from each file; state the answer source per run (saved nano outputs, constructed controls, resident-mini) as the file records it, and the `scripted-chat` runtime binding field if present. Add a separate row for the seven-run tuning history (2/30 to 21/30) marked "receipts outside the repository; the guide records runs 1 and 7 as incomplete submissions; corpus unchanged".
* Limits strip from the guide: 6 items and one sample per run; non-deterministic model; AI-generated labels, expert review unperformed; rubric fit, not legal correctness; the judge `gpt-6.2-sol` is not on the current Microsoft Learn judge table; the Evals API deprecation warning (shutdown date 2026-11-30) means the contract must be rechecked before another hosted run; hosted judging is opt-in.
* Add the page after `B30` as the last appendix page; add a linked row to the Q&A index (`QX`) and a return link; declare the navigation exception for `QX` and `B31` as the builder requires (P05-T01); add its code to the appendix route if the route enumerates them.
* Add an owner open item: confirm showing the 1 to 3 of 6 results to a CxO panel, and the guide contradiction on run 7.
* Link from `S28` as an appendix reference only if chips are allowed there; spoken pages carry no chips, so link only from the index and notes.

References:
* [src/agents/evals/](../../../src/agents/evals/): `staff_grounding_*_v1.json` result files
* [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json): `QX`, `B30`, `index_links`

Dependencies:
* P04-T01

<!-- rpi:task id=P04-T03 -->
#### [x] P04-T03: Runbook evals beat and fallback

Goals:
* The presenter has the evals line, a fallback if asked for a live run, and a Q&A answer that explains why 21 of 30 and 1 to 3 of 6 differ.

Requirements:
* FR-006

Details:
* Add the beat after the traced-question beat with its clock (05:00 to 05:30). Fallback: "Evals run offline against a reference set; I will not run one live." Update later clocks by 30 s.
* Add the short Q&A answer and the explicit statement that GPT-6.2 is judge only.

References:
* [docs/capstone/demo/runbook.md](../../../docs/capstone/demo/runbook.md): traced-question beat, Q&A section

Dependencies:
* P04-T01

<!-- rpi:phase id=P05 -->
### [x] P05: Reorder, build, document and test

Goals:
* The package builds with the new pages in their specified positions, every reference follows, and the tests and guards describe the new deck.

Dependencies:
* P02, P03, P04

Changes in the map: `slides.json` physical order, `Invoke-Capstone.ps1` validators and route data, `Test-DeckInsertion.ps1` guard data, `test_capstone_pitch_docs.py` and the generated deliverables.

<!-- rpi:task id=P05-T01 -->
#### [x] P05-T01: Generalise the builder validators and guards

Goals:
* The builder, verifier and guards accept a 64-slide manifest with two more inserted pages, a 20 s buffer and the new parts, so the build reaches verification.

Requirements:
* FR-005
* NFR-002

Details:
* `tools/capstone/Invoke-Capstone.ps1`: allow a 64 count in `Assert-DeckDefinition` (line 101); generalise the single-insertion assert (line 105 and the part 55 branch near line 130) so new parts 63 and 64 are accepted by code and manifest rather than by a fixed number; allow a 20 s buffer in `Assert-PresentationRoute` (line 195); allow appended-page and package-member sets to include slides 63 and 64; keep immutable baseline checks.
* Declare the navigation exception for `QX` (new index row) and `B31` (return link) so `Test-DeckCandidate`'s native action-count comparison passes by declaration, not by loosening.
* `tools/capstone/Test-DeckInsertion.ps1`: replace literal page numbers, index-jump parts (`slide61.xml,slide62.xml`), appendix chip ranges, appended-page and navigation strings with lookups by code and part from the manifest, as the last placement fix did for other checks; extend for S28 and B31.
* Add a unit test that the validators accept the 64-page manifest and still reject an unknown count, a missing part and a buffer outside the allowlist.

References:
* [tools/capstone/Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1): `Assert-DeckDefinition`, `Get-InsertionParts`, `Assert-PresentationRoute`, `Test-DeckCandidate`
* [tools/capstone/Test-DeckInsertion.ps1](../../../tools/capstone/Test-DeckInsertion.ps1)

Dependencies:
* P01-T02

<!-- rpi:task id=P05-T02 -->
#### [x] P05-T02: Insert, renumber and remap

Goals:
* `S28` sits at physical page 31 and `B31` at page 64; every manifest number, Q&A index row, page reference in current docs and catalog `slides` entry follows the new numbers.

Requirements:
* FR-005
* NFR-002

Details:
* Current physical to new physical: pages 1 to 30 unchanged; 31 to 62 become 32 to 63; `S28` is 31; `B31` is 64. The mapper is keyed to current physical pages (not the baseline), applied to the manifest, catalog `slides`, QX rows and prose rows, the runbook, READMEs and the review document; leave historic reviews and `history/` in old numbering. Verify with a test that every code in the manifest equals its position in the built deck and that each "page N" in current docs resolves to the intended code.
* Update the route constants (buffer 20 s, 760 s) and the `timing_preserved` and clock revision text.

References:
* [docs/capstone/source/review-2026-12-03.md](../../../docs/capstone/source/review-2026-12-03.md): old-to-new map

Dependencies:
* P04-T02
* P05-T01

<!-- rpi:task id=P05-T03 -->
#### [x] P05-T03: Tests and documents

Goals:
* The tests fail if a persona page falls back to initials or runs past its word budget, if a model name contradicts the deployment list, if GPT-6.2 appears outside eval pages, if the evals pages are missing from the route and index, or if the EPC C objective is called a forecast.

Requirements:
* FR-001 to FR-008
* NFR-002
* NFR-004

Details:
* Add a few focused tests to `tools/test_capstone_pitch_docs.py` using the `page_of()` helper; do not copy test cases: persona page has the portrait and four icon pictures, no `Story-5-disc-*` shape and at most 130 visible words; no visible text outside eval pages names GPT-6.2 and no text names `gpt-5.4-mini`; evals pages are in the route and the Q&A index with links; pages 7 and 8 visible text, notes and current docs never pair "forecast" with the EPC C aim, and use "Objective" and "TARGET PATH".
* Update the capstone READMEs, `docs/reference/README.md`, `docs/reference/log.md` and the review document: new page map, open items (purpose of `gpt-5.4-mini`, portrait provenance, confirm showing the weak scores, guide contradiction on run 7, rehearsal of S24 and S28, route buffer 20 s).
* Prose follows the owner voice and the Markdown conventions (no em dashes, ASCII).

References:
* [tools/test_capstone_pitch_docs.py](../../../tools/test_capstone_pitch_docs.py)

Dependencies:
* P05-T02

<!-- rpi:task id=P05-T04 -->
#### [x] P05-T04: Build, verify, render and deliver

Goals:
* The regenerated PPTX, PDF, script, Q&A and validation record match the sources, the changed pages were inspected as native renders, and each acceptance condition was checked.

Requirements:
* NFR-001
* NFR-002
* NFR-004
* FR-005

Details:
* Delivery order: Build (fresh directory), Verify, native PowerPoint render, `deliver-pitch.py`, pytest with junit, `deliver-pitch.py --tests`, PowerShell guards (`Test-DeckInsertion`, `Test-CostStatus`, `Test-NativeShapes`, `Test-SourceHashes`).
* Native render: run the Windows PowerPoint COM helper through WSL interop (`render-native.sh` in the session files, used successfully earlier in this session). If it cannot run, record NFR-002's render criterion as not met in the review document rather than reporting a pass.
* Timing gate: count the SAY words of every spoken page from the generated script and fail above about 2.5 words a second of its slot (S24 at most 100 words, S28 at most 75). If the owner's rehearsal runs the route over 13:00, trim the Now / Next / Later beat first.
* NFR-001 check: search the repository changes and the built package for the tenant domain, the tenant sign-in address and the account object ID (must return nothing), and verify catalog hashes.
* Inspect pages 5, 7, 8, 20 to 22, 30, 31 and 64 at full size and the contact sheet; check 0 new text-fit flags.
* Content-economy gate: this is a focused-tier change with no deployment, security or SQL impact; record the tier and its basis.

References:
* [docs/capstone/source/README.md](../../../docs/capstone/source/README.md): build and verify commands

Dependencies:
* P05-T03

## User Decisions and Requirements

### Confirmed User Direction

* "align model wording to the actual models we are using on presentation and runbook, check what's deployed in Azure".
* "GPT6.2 is only used for evals, explain evals in the presentation too to show how we know if the agents are providing the right answers".
* "trim the persona text, use pictures for Aadi Kapoor (extract them from entra-azure) and some relevant icons instead of the initials".
* "run a full RPI, but take all the instructions from the Presentation Communications Strategist too for the presentation changes."
* "review wording of pages 7 and 8, is the 60K home at EPC C by April 2030 a forecast or the objective the company set? My forecast is that we need to fix around 15600 homes, this is a statistical forecast, but review the every home target wording, if it's not a forecast but what they are aiming for, change it for something like objective or kpi, but not forecast."
* Earlier: keep the visuals, no text walls, deck palette and frame; synthetic names allowed, real panellist names never appear; push authorised, no merge.

### Planning Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Rationale or input needed | Evidence | Planning impact |
|-------|---------------------------|--------|-------|---------------------------|----------|-----------------|
| D1 | Evals as one spoken slide plus one appendix page | confirmed | agent | Owner asked for evals in the presentation; notes only would hide it | Research D2, C6 | P04 |
| D2 | Spoken slide length 30 s; route 760 s (12:40), buffer 20 s | confirmed | agent | Supersedes research D5 (35 s, 12:45, 15 s): the slide follows the demo so no demo clock moves, and page 5 keeps 40 s with fewer words; keeps the 2:00 reserve | C15 | P04-T01, P05-T01, P05-T02 |
| D3 | Icons from Fluent (MIT) as catalogued PNGs, portrait as PNG | confirmed | agent | Fluent 2 is the owner-selected design system; PNG avoids a content-type change | Research C12 | P01 |
| D4 | `gpt-5.4-mini` unnamed | confirmed | agent | No evidence of use | C1 | P03 |
| D6 | Objective, forecast and target path labels as in P03-T03 | confirmed | agent | Owner direction; case study and addendum wording (C16, C17) | Research C16 to C18 | P03-T03 |
| D5 | Show eval counts as counts; label the seven-run tuning history as tuning, not quality; say only what the committed guide supports | confirmed | agent | Honesty labels are a deck constraint; critique PC-004 | C9, C10 | P04 |
| D7 | Show the 1 to 3 of 6 results on the spoken evals slide | proposed | user | Honest labelling is standing direction; the owner did not name the numbers; confirm at review, one-line fallback available | C6, C10 | P04-T01 |

## Planning Readiness and Next Step

| Field | Record |
|-------|--------|
| Planning execution and readiness | Complete; Ready |
| Decision participation | agent-owned (automatic RPI; owner direction recorded above) |
| Blockers | none |
| Latest critique | [.copilot-tracking/reviews/plans/2026-12-03/capstone-models-evals-personas-plan-critique.md](../../reviews/plans/2026-12-03/capstone-models-evals-personas-plan-critique.md) with Revise; all findings dispositioned |
| Relevant research | [.copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md](../../research/2026-12-03/capstone-models-evals-personas-research.md) |
| Plan | `.copilot-tracking/plans/2026-12-03/capstone-models-evals-personas-plan.md` |
| Changes-record role | `.copilot-tracking/changes/2026-12-03/capstone-models-evals-personas-changes.md` is implementation evidence |
| Continuation owner | confirmed automatic RPI session |
| Required gates or confirmations | none pending; no deployment, role, network or spending change |
| Next action | Implement P01 (critique complete; Revise findings applied) |

## Goals

* The deck names only models that are deployed and used, and explains GPT-6.2 as the judge.
* A CxO understands how answer quality is measured and what the current score means.
* The first content slide is visual and light.

## Scope and Non-Goals

### In Scope

* `docs/capstone` (manifest, assets, runbook, READMEs, generated deck and pitch files), `tools/capstone`, `tools/test_capstone_pitch_docs.py`, `docs/reference/README.md` and `log.md`.

### Non-Goals

* Running new evals, changing deployments, roles, networks or spending limits, rehearsal, merging the PR.
* Naming or using `gpt-5.4-mini`.
* Changing the deck palette, fonts, frame or slide size.

## Functional Requirements

* FR-001: Page 5 shows Aadi Kapoor's circular portrait and four icons instead of initials, in at most 130 visible words, keeping the four rows.
* FR-002: Every model name in visible text, notes, script and runbook matches the deployments (GPT-4.1 nano staff, GPT-4.1 mini resident, Decision 1.1 gap check); GPT-6.2 appears only as the evaluation judge.
* FR-003: One spoken evals slide follows the traced-question slide in the custom show and explains reference set, answers, judge, rubric and human review with two labelled results.
* FR-004: One appendix page lists the eval runs, failed dimensions and limits and is linked from the Q&A index.
* FR-005: Spoken route at most 13:00 with at least 2:00 reserve; appendix and Q&A index numbers follow the new pages.
* FR-006: Script, runbook and notes carry the evals and persona lines, a models table and updated clocks.
* FR-007: The review document lists the open items created by this change.
* FR-008: Pages 7 and 8, their notes and every current doc that quotes them call the EPC C aim an objective, reserve "forecast" for the 15,600-home workload, and call the cumulative line and 88 a week the target path and KPI; no visible text calls the objective a forecast.

## Non-Functional Requirements

* NFR-001: Every picture has alt text, a source, a licence or provenance and a hash; no tenant address or identifier enters the repository.
  * Objective threshold or evaluation condition: catalog check and a search for the tenant domain and object ID return nothing.
* NFR-002: Existing guards, tests and the native render pass with 0 new text-fit flags.
  * Objective threshold or evaluation condition: Build, Verify, four PowerShell guards and pytest all green on the final head.
* NFR-003: Figures are labelled and not overclaimed.
  * Objective threshold or evaluation condition: counts, not quality percentages; 21 of 30 labelled rubric fit; GPT-6.2 labelled evaluation only.
* NFR-004: Changed spoken pages carry one claim and at most about 110 visible words, in the deck's palette and fonts.
  * Objective threshold or evaluation condition: word counts from the delivered PPTX.

## Risks and Open Questions

| Priority | Type | Risk, question, or planning item | Affected work | Impact | Smallest action or evidence needed | Owner |
|----------|------|----------------------------------|---------------|--------|------------------------------------|-------|
| H | risk | 20 s route buffer | P04-T01 | Q&A reserve | Rehearse; trim a later beat | user |
| M | risk | Icon names differ in Fluent | P01-T01 | Rework | Verify the raw file exists before use | planner |
| M | risk | Picture on a native page trips an audit | P01-T02 | Build fails | Extend the guard narrowly with a test | planner |
| H | risk | Builder validators reject 64 pages, a 20 s buffer and two insertions | P05-T01 | Build fails before verification | Generalise the validators with a test (PC-001) | planner |
| M | risk | Windows PowerPoint render unavailable | P05-T04 | Render criterion unproven | Record as not met; do not report a pass (PC-003) | planner |
| M | open question | Owner confirms showing 1 to 3 of 6 on a spoken page, and the guide contradiction on run 7 | P04-T01, P04-T02 | Reputational | Owner decision at review; one-line fallback hides the strip (PC-009) | user |
| M | open question | Portrait origin not independently verified | P01-T01, P02-T01 | Provenance challenge | Owner confirms use; catalog states the limit (PC-006) | user |
| M | open question | Purpose of `gpt-5.4-mini` | P03 | Panel question | Owner states it | user |
| L | risk | Page 32-row renumbering misses a reference | P05-T02 | Wrong page cited | Mapper plus test over current docs | planner |

## Dependencies

* Azure CLI read access to the account and Graph for the portrait (already used).
* Playwright Chromium for icon rendering; Windows PowerPoint COM for the native render.

## Sources

* [.copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md](../../research/2026-12-03/capstone-models-evals-personas-research.md): evidence C1 to C15.
* [.copilot-tracking/reviews/logs/2026-12-03/capstone-product-argument-v3-review.md](../../reviews/logs/2026-12-03/capstone-product-argument-v3-review.md): RV-001, RV-002 and owner decisions.
* AMA Presentation Communications Strategist instructions: audience archetypes, one claim per slide, evidence labelling.

## Critique Disposition

* Critique setting and provenance: standard; first-task default
* Critique status: Complete
* Latest critique and verdict: [.copilot-tracking/reviews/plans/2026-12-03/capstone-models-evals-personas-plan-critique.md](../../reviews/plans/2026-12-03/capstone-models-evals-personas-plan-critique.md); Revise
* Earlier critiques: none
* Limitations: the lenses did not read `slides.json` or the runbook

| Critique run and finding | Disposition | Action owner | Exact resolving evidence | Decision route | Plan response or residual risk |
|--------------------------|-------------|--------------|--------------------------|----------------|--------------------------------|
| PC-001 | resolved | planning parent | Build and Verify pass on 64 slides; validator test | direct | New P05-T01 generalises the validators |
| PC-002 | resolved | planning parent | Code-to-page test; guard output | direct | P05-T01 and P05-T02 map current physical pages and update the guard data |
| PC-003 | resolved | planning parent | Render directory or recorded gap | direct | P05-T04 names the helper and a not-met path |
| PC-004 | resolved | planning parent | B31 rows tied to files; reworded S28 | direct | P04-T01, P04-T02 limit claims to the guide |
| PC-005 | resolved | planning parent | Notes cite the addendum passage | direct | P03-T03 date source |
| PC-006 | resolved | planning parent | Catalog text; owner open item | direct | P01-T01 states the limit |
| PC-007 | resolved | planning parent | `licence_source` in catalog | direct | P01-T01 fetches the licence first |
| PC-008 | resolved | planning parent | Wording in notes and runbook | direct | P03-T01 attributes the resident binding |
| PC-009 | accepted with risk | user | Owner confirms at review | owner confirmation | D7 and a fallback |
| PC-010 | resolved | planning parent | Word counts from the script | direct | D2 supersedes research D5; P05-T04 timing gate |
| PC-011 | resolved | planning parent | New tests and search output | direct | P05-T03 and P05-T04 |
| PC-012 | resolved | planning parent | Word count from the PPTX | direct | One budget of 130 words, enforced by test |
| PC-013 | resolved | planning parent | No `Story-5-disc-*` shape | direct | P02-T01 removal mechanism |
| PC-014 | resolved | planning parent | Plan text | direct | Counts corrected; research D5 marked superseded |

## Artifact Self-Check

* [x] Executive Summary, What You May Not Know and the Phase Checklist come first.
* [x] Confirmed direction, decisions, readiness, goals, scope, requirements and risks are consistent.
* [x] Participation and provenance are recorded.
* [x] Every FR and NFR is cited by a task.
* [x] Every phase has Goals, Dependencies and a map line; every task has the five blocks.
* [x] Open items live in tables.
* [x] The change map shows the changed parts and their connections.
* Checked sections: all
* Missing or limited sections: none

## Follow-Up Items

* None

## Handoff

* Authoritative implementation handoff: Planning Readiness and Next Step
