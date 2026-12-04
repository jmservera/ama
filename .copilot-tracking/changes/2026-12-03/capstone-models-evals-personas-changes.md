<!-- markdownlint-disable-file -->
# RPI Changes: Capstone deck model wording, evals explanation and persona visuals

## Metadata

* Task ID: capstone-models-evals-personas
* Related plan: [.copilot-tracking/plans/2026-12-03/capstone-models-evals-personas-plan.md](../../plans/2026-12-03/capstone-models-evals-personas-plan.md)
* Implementation date: 2026-12-03

## Execution Status

* Status: Complete
* Declared invocation scope: full plan
* Completed scope markers: P01, P02, P03, P04, P05 and every task in them
* All remaining active-plan markers: none
* Status basis: every task is checked and has validation evidence below; hosted checks for the pushed head are not yet observed and the owner confirmations in the review document remain open

## Execution Summary

The capstone deck is now 64 pages. Pages 20 to 22 and 30 name the deployed models; page 31 explains how the answers are measured and page 64 lists the evaluation runs; page 5 is a 129-word persona page with Aadi Kapoor's portrait and four icons; pages 7 and 8 call the EPC C aim an objective and keep "forecast" for the 15,600-home workload. The builder, guards, tests, runbook, READMEs, review document and generated PPTX, PDF, script and Q&A follow.

## Completed Work

### Persona media support in the builder (P01)

* Related phase or task: P01-T01, P01-T02
* Files:
  * [docs/capstone/source/assets/personas/](../../../docs/capstone/source/assets/personas)
  * [docs/capstone/source/assets/catalog.json](../../../docs/capstone/source/assets/catalog.json)
  * [tools/capstone/Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1)
* Behavior or functionality changed: the catalog holds a portrait and four Fluent icons with source, hash, provenance and the Fluent licence text hash; the builder accepts `persona-*` and `icon-*` media and an optional ellipse crop, only on the persona page.
* Validation: Build and Verify passed with the new assets; `Test-DeckInsertion` refuses images on other appended pages and foreign assets on the persona page.

### Persona page with fewer words, a portrait and icons (P02)

* Related phase or task: P02-T01
* Files:
  * [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json)
* Behavior or functionality changed: page 5 drops from 206 to 129 visible words, shows Aadi Kapoor's circular portrait and icons for the sponsor, resident, contractor and reviewers on tinted circles, and its speech falls to 84 words. The five initials discs are gone.
* Validation: passed; native render of page 5 inspected, 0 text-fit flags; a test limits words and requires five pictures.

### Wording that tells the truth: models, objective and forecast (P03)

* Related phase or task: P03-T01, P03-T02, P03-T03
* Files:
  * [tools/capstone/Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1)
  * [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json)
  * [docs/capstone/demo/runbook.md](../../../docs/capstone/demo/runbook.md)
* Behavior or functionality changed: pages 20 to 22 read "GPT-4.1 nano · mini" and "Decision 1.1, gap check, gated"; page 30 step 5 names GPT-4.1 nano for staff; the runbook has the five-deployment table read from Azure on 3 December. Pages 7 and 8 read "Objective: every Zava home at EPC C by April 2030", the chart tag reads TARGET, the source line separates the objective, the proposed standard and the 15,600-home forecast, and the notes explain the target path and cite the SRS MEES date.
* Validation: passed; tests assert no old model string, GPT-6.2 only on pages 31 and 64, no `gpt-5.4-mini`, and no "forecast" for the objective on pages 7 and 8.

### Evals: how the answers are measured (P04)

* Related phase or task: P04-T01, P04-T02, P04-T03
* Files:
  * [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json)
  * [docs/capstone/demo/runbook.md](../../../docs/capstone/demo/runbook.md)
* Behavior or functionality changed: a spoken 30-second page 31 shows four steps and two labelled results (1 to 3 of 6 on baseline questions; 2 to 21 of 30 as tuning, not quality) and the line "the measured results do not yet support raising autonomy". Page 64 lists each committed run with judge, answers judged, result, failed checks and the guide's limits. The index row 64 links to it and the runbook has the beat, a fallback and an answer for the two score types.
* Validation: passed; native renders of pages 31 and 64 inspected; route totals 760 s with a 20 s buffer and the 2:00 reserve.

### Builder validators, remap, tests and documents (P05)

* Related phase or task: P05-T01, P05-T02, P05-T03, P05-T04
* Files:
  * [tools/capstone/Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1)
  * [tools/capstone/Test-DeckInsertion.ps1](../../../tools/capstone/Test-DeckInsertion.ps1)
  * [tools/test_capstone_pitch_docs.py](../../../tools/test_capstone_pitch_docs.py)
  * [docs/capstone/README.md](../../../docs/capstone/README.md)
  * [docs/capstone/source/README.md](../../../docs/capstone/source/README.md)
  * [docs/capstone/source/review-2026-12-03.md](../../../docs/capstone/source/review-2026-12-03.md)
  * [docs/capstone/pitch/README.md](../../../docs/capstone/pitch/README.md)
* Behavior or functionality changed: the builder accepts a 64-page manifest and a 20 s buffer; the insertion guard checks the new pages, sections and three index links; pages 31 to 62 moved to 32 to 63 with every reference remapped (baseline-numbered notes left for the builder to map); five focused tests were added; the regenerated PPTX, PDF, script, Q&A and receipt match the sources; the review document carries the new route, map, open items and a version 3b section.
* Validation: passed; see the validation record.

## Implementation-Time Plan Updates

### Remap applies to authored physical numbers only

* Affected plan area or markers: P05-T02
* What changed: the mapper applies in practice to native and text pages written in physical numbers. Revised notes of baseline-part records keep baseline numbers because the builder maps them.
* Why: a first blanket remap double-shifted B06 and B13 navigation notes; the existing test caught it.
* Triggering evidence: failing `test_revised_appendix_navigation_matches_physical_pages` before correction.
* User answer or decision: none needed.
* Reconciliation performed: baseline-part revised notes restored from HEAD, the page 7 edit reapplied, rebuilt, delivered, 32 tests passing.
* Planning and critique state: not needed.

### Page 7 chart tag shortened

* Affected plan area or markers: P03-T03
* What changed: the chart tag reads TARGET, not TARGET PATH, so it fits its chip on one line.
* Why: the native render showed a wrapped chip.
* Triggering evidence: render of page 7 before correction.
* User answer or decision: none needed.
* Reconciliation performed: rule, test and docs agree; notes still say target path.
* Planning and critique state: not needed.

## Business Alignment

* None

## Validation Record

| Check | Scope | Status | Evidence or reason |
|-------|-------|--------|--------------------|
| `Invoke-Capstone.ps1 -Action Build` and `-Action Verify` | 64-slide package | Passed | 64 slides, 64 notes, 344 members, 120 actions, single pitch clock |
| Native PowerPoint render and audit | 64 pages | Passed | 0 changed or revised overflow flags; pages 5, 7, 8, 20, 21, 30, 31, 33, 64 inspected |
| `Test-DeckInsertion.ps1` | Positions, sections, links, mutations | Passed | Seven denied definition mutations, four denied appended-page mutations |
| `Test-CostStatus.ps1`, `Test-NativeShapes.ps1`, `Test-SourceHashes.ps1` | Protected cost, native shapes, hashes | Passed | 32 native-shape checks |
| `python3 -m pytest tools/test_capstone_pitch_docs.py` | Capstone docs and deck | Passed | 32 tests, 154 subtests |
| NFR-001 search | Changed files, PPTX, PDF, portrait | Passed | No tenant domain, sign-in address or object ID; portrait has no EXIF or XMP |
| Timing gate | S24 and S28 speech | Passed | 84 and 66 words against limits of 100 and 75 |
| Hosted checks | Exact pushed head | Unavailable | Not yet pushed at this point; absent is not success |
| Rehearsal, projector, screen-reader | Deck | Unavailable | Not performed; open owner item |

## Pre-Review Reconciliation

* Plan markers and task-local context: current; all 18 markers checked
* Completed-work entries and handoff prose: current
* Validation, blockers, remaining work, and follow-up items: no blockers; owner items listed in the review document (portrait origin, scores on a spoken page, run 7 provenance, April 2030 wording, `gpt-5.4-mini` purpose, rehearsal)
* Review readiness: ready
