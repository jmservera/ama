<!-- markdownlint-disable-file -->
# RPI Changes: Page 5 margins and review fixes

## Metadata

* Task ID: capstone-slide5-margins-and-review-fixes
* Related plan: [.copilot-tracking/plans/2026-12-03/capstone-slide5-margins-and-review-fixes-plan.md](../../plans/2026-12-03/capstone-slide5-margins-and-review-fixes-plan.md)
* Implementation date: 2026-12-03

## Execution Status

* Status: Complete
* Declared invocation scope: full plan
* Completed scope markers: P01, P02 and their tasks
* All remaining active-plan markers: none
* Status basis: every task has a changes entry and validation below; these changes were validated but not reviewed (child loop default); hosted checks for the pushed head are not yet observed

## Execution Summary

Page 5 text now has larger margins inside the Asks, Gets, AI does and Decides cells and the name labels, with slightly taller Asks boxes so the resident question keeps its three lines. The five accepted findings of the parent review are fixed.

## Completed Work

### Larger text margins on page 5 (P01-T01)

* Related phase or task: P01-T01
* Files:
  * [tools/cowork-native-recovery/Invoke-StoryReview.ps1](../../../tools/cowork-native-recovery/Invoke-StoryReview.ps1)
  * [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json)
* Behavior or functionality changed: a native element can set its text insets (`inset`, 0 to 0.5 inch, one value or four); page 5 cells use 0.14 inch left and right and 0.06 inch top and bottom, the name labels 0.04 to 0.06. Other elements keep their defaults.
* Validation: native render of page 5 inspected, 0 text-fit flags; Build, Verify and guards pass.

### Eval wording matches the evidence (P02-T01)

* Related phase or task: P02-T01
* Files:
  * [docs/capstone/source/slides.json](../../../docs/capstone/source/slides.json)
  * [docs/capstone/demo/runbook.md](../../../docs/capstone/demo/runbook.md)
  * [docs/capstone/pitch/README.md](../../../docs/capstone/pitch/README.md)
* Behavior or functionality changed: page 31 reads "0 to 3 of 6" and "after seven tuning runs"; page 64 shows the live rerun as run 2 (1 of 6) and run 1 (0 of 6) and the tuning row as seven hosted tuning runs; the page 64 note and the runbook say the same and no longer claim every run used six baseline questions.
* Validation: passed; render of pages 31 and 64 inspected.

### Lock file out of the repository (P02-T02)

* Related phase or task: P02-T02
* Files:
  * [.gitignore](../../../.gitignore)
* Behavior or functionality changed: the PowerPoint lock file is untracked and `~$*` is ignored.
* Validation: `git check-ignore` matches the lock file path; no lock file in `git status`.

### Page 7 footer and guard precision (P02-T03)

* Related phase or task: P02-T03
* Files:
  * [tools/capstone/Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1)
  * [tools/capstone/Test-DeckInsertion.ps1](../../../tools/capstone/Test-DeckInsertion.ps1)
  * [tools/test_capstone_pitch_docs.py](../../../tools/test_capstone_pitch_docs.py)
  * [docs/capstone/source/README.md](../../../docs/capstone/source/README.md)
* Behavior or functionality changed: the page 7 footer is "Zava's objective, standard proposed. Forecast: 15,600 homes. EHS 2024-25 · SRS MEES · Warm Homes SHF 3 · see notes"; the full source names stay in the notes. The one-line box cannot hold the baseline names, so "impact assessment" and "wave 3" are shortened (RV-004 partly resolved, residual risk accepted). The insertion guard derives its chipless set, jump targets and navigation expectations from the manifest; the buffer mutant changes the slot too, so only the allowlist refuses it; the model test reads notes; the source README says baseline records keep baseline wording.
* Validation: passed; 32 tests, 154 subtests; all four guards.

## Implementation-Time Plan Updates

### Asks boxes made 0.1 inch taller

* Affected plan area or markers: P01-T01
* What changed: the Asks boxes start at 2.46 inch and are 0.92 inch tall.
* Why: with the larger insets the resident question needed the room.
* Triggering evidence: first render after the inset change.
* User answer or decision: none needed.
* Reconciliation performed: re-rendered; 0 text-fit flags.
* Planning and critique state: not needed.

## Business Alignment

* None

## Validation Record

| Check | Scope | Status | Evidence or reason |
|-------|-------|--------|--------------------|
| Build and Verify | 64-slide package | Passed | 64 slides, 120 actions |
| Native render | 64 pages | Passed | 0 text-fit flags; pages 5, 7, 31 and 64 inspected |
| `Test-DeckInsertion.ps1`, `Test-CostStatus.ps1`, `Test-NativeShapes.ps1`, `Test-SourceHashes.ps1` | Guards | Passed | |
| `python3 -m pytest tools/test_capstone_pitch_docs.py` | Docs and deck | Passed | 32 tests, 154 subtests |
| Hosted checks | Pushed head | Unavailable | Not yet pushed at this point |

## Pre-Review Reconciliation

* Plan markers and task-local context: current
* Completed-work entries and handoff prose: current
* Validation, blockers, remaining work, and follow-up items: no blockers; optional follow-ups remain (pages 21 and 22 sign-in text; page 30 step 7 chip)
* Review readiness: ready; not reviewed, per the child loop default
