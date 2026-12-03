<!-- markdownlint-disable-file -->
# RPI Plan: Page 5 margins and review fixes

## Task Metadata

* Task ID: capstone-slide5-margins-and-review-fixes
* Task slug: capstone-slide5-margins-and-review-fixes
* Plan date: 2026-12-03

## Executive Summary

* Bottom line: Increase the text margins inside the page 5 boxes, and fix the five accepted findings of the review of the parent task (eval wording, stray lock file, a note, the page 7 footer, guard precision).
* Why this matters: page 5 text currently touches the edges of its filled cells; the eval wording must not be more favourable than the guide.
* Planning result: Complete; ready. Critique skipped (child loop default); review skipped (child loop default).
* Confidence and uncertainty: High; margins need a native render to confirm fit.

### What You May Not Know

* The shared native-shape helper hard-codes tiny insets (0.02 inch left and right). A per-element `inset` option is the smallest change.
* Larger insets narrow the text area; the resident Asks box already wraps to three lines and may need a smaller inset or a taller box.

## Phase Checklist

Changes touch only existing parts: `tools/cowork-native-recovery/Invoke-StoryReview.ps1` (inset option), `docs/capstone/source/slides.json` (page 5 insets, eval wording, note), `tools/capstone/Invoke-Capstone.ps1` (page 7 footer rule), the guard and test files, the runbook and the deck folder.

<!-- rpi:phase id=P01 -->
### [x] P01: Page 5 margins

Goals:
* Text in the page 5 cells has comfortable margins and still fits.

Dependencies:
* None

Changes in the map: `Invoke-StoryReview.ps1` gains an `inset` option; `slides.json` page 5 elements use it.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Add an inset option and apply it to page 5

Goals:
* A native element can set its text insets; the Asks, Gets, AI and Decides cells and the who labels on page 5 use larger insets.

Requirements:
* FR-C01

Details:
* `inset` in inches, one number or `[left, top, right, bottom]`; default unchanged for every other element.
* Start with 0.12 left and right and 0.06 top and bottom on the filled cells; 0.05 on the who labels; re-render and adjust until 0 new text-fit flags.

References:
* [tools/cowork-native-recovery/Invoke-StoryReview.ps1](../../../tools/cowork-native-recovery/Invoke-StoryReview.ps1): `Add-NativeShape`

Dependencies:
* None

<!-- rpi:phase id=P02 -->
### [x] P02: Accepted review findings

Goals:
* RV-001 to RV-005 of the parent review are resolved.

Dependencies:
* None

Changes in the map: eval strings in `slides.json` and the runbook; the page 7 footer rule; guard and test precision; the lock file removed.

<!-- rpi:task id=P02-T01 -->
#### [x] P02-T01: Eval wording (RV-001, RV-003)

Goals:
* Pages 31 and 64, the runbook and the script say "seven tuning runs", show the live rerun as 0 and 1 of 6, state the range as 0 to 3 of 6, and the page 64 note matches its rows.

Requirements:
* FR-C02

Details:
* Page 31: "after seven tuning runs. Tuning, not quality"; headline "0 to 3 of 6" with "pass on the baseline questions, by run".
* Page 64: tuning row "Seven hosted tuning runs, one 30-case corpus"; live row "Run 2: 1 of 6; run 1 with bare citation ids: 0 of 6"; speech for page 31 says "zero to three".

References:
* [.copilot-tracking/reviews/logs/2026-12-03/capstone-models-evals-personas-review.md](../../reviews/logs/2026-12-03/capstone-models-evals-personas-review.md): RV-001, RV-003

Dependencies:
* None

<!-- rpi:task id=P02-T02 -->
#### [x] P02-T02: Lock file (RV-002)

Goals:
* The lock file is out of the repository and cannot be committed again.

Requirements:
* FR-C03

Details:
* `git rm` the file; ignore `docs/capstone/deck/~$*`; close PowerPoint before delivery if it holds the file.

References:
* [.gitignore](../../../.gitignore)

Dependencies:
* None

<!-- rpi:task id=P02-T03 -->
#### [x] P02-T03: Page 7 footer and guard precision (RV-004, RV-005)

Goals:
* The page 7 footer keeps its source names; guards and tests derive page data and isolate what they test.

Requirements:
* FR-C04
* FR-C05

Details:
* Footer rule anchored to the prefix, with the box height enlarged for two lines.
* `Test-DeckInsertion.ps1`: chipless set and jump targets from the manifest; the buffer mutant also changes the slot so only the allowlist refuses it; the model test reads notes too.

References:
* [tools/capstone/Test-DeckInsertion.ps1](../../../tools/capstone/Test-DeckInsertion.ps1)
* [tools/test_capstone_pitch_docs.py](../../../tools/test_capstone_pitch_docs.py)

Dependencies:
* None

## User Decisions and Requirements

### Confirmed User Direction

* "Increase textbox margins in slide 5 to make it look better"
* Parent session direction: full RPI, Presentation Communications Strategist instructions for slide changes, push authorised, no merge.

### Planning Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Rationale or input needed | Evidence | Planning impact |
|-------|---------------------------|--------|-------|---------------------------|----------|-----------------|
| D1 | Accept RV-001 to RV-005 | confirmed | agent | Agent-owned review decisions | Review record | P02 |
| D2 | Show the live run 1 result (0 of 6) | confirmed | agent | Honest labelling is standing direction | issue-2741 live-verify note | P02-T01 |

## Planning Readiness and Next Step

| Field | Record |
|-------|--------|
| Planning execution and readiness | Complete; Ready |
| Decision participation | agent-owned |
| Blockers | none |
| Latest critique | skipped (child loop default) |
| Plan | `.copilot-tracking/plans/2026-12-03/capstone-slide5-margins-and-review-fixes-plan.md` |
| Next action | Implement P01 and P02 |

## Functional Requirements

* FR-C01: page 5 cells and labels have larger text margins with no text-fit flag.
* FR-C02: eval pages and runbook say "seven tuning runs", show 0 to 3 of 6 and the live 0 and 1 of 6, and the page 64 note matches its rows.
* FR-C03: no lock file is tracked.
* FR-C04: the page 7 footer keeps its source names and "assumptions in notes".
* FR-C05: guards derive page data from the manifest; the buffer mutant isolates the allowlist; the model test reads notes.

## Critique Disposition

* Critique setting and provenance: skip; child loop default
* Critique status: skipped

## Follow-Up Items

* Optional, outside scope: pages 21 and 22 sign-in text; page 30 step 7 chip evidence.
