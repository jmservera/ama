# Research: issue 2705 documents tab UX (live)

Date: 2026-12-02. Research disposition: executed. Planning Readiness: Ready.

## Findings

* `documentsPanel` in `src/api/src/zava_forward/api/web/app.js` renders the shared `caseSession.documentBox` (`out`) at the end of the card, after the upload form, so a Read with AI result lands below Add document. The box is a per-session element that the case draft-replacement guard (`confirmCaseDraftReplacement`) inspects, so it must stay one element; it can be moved under the clicked row.
* The gap-check footer is the literal string `... Unapproved. No record changed.` in the same function; it names no subject and no next step.
* `src/core/.../reference_grounding.py` already holds `ReferenceGrounding`, `TOPICS`, `DISPLAYABLE_SOURCES` and link hosts. The API builds one instance (`references` in `App.__init__`) over the law store. `/api/law/documents/{id}` (from #2693) is opened in page by `GroundingReader.button("reference/<id>")` (`grounding-reader.js`), already used by `assistants.js`.
* Gap results (`core/gap_check.py`) and read-doc results carry only case-file sources. Mapping kinds to topics: EPC to stock-prioritisation (MEES), Survey and Design to assessment-preparation (PAS 2035 overview), Consent to works-resident-coordination, Funding evidence to funding-evidence (WHSHF annex).
* Boundary: worker rpi-2697-live owns `chat_panel.py` and chat fallbacks. This work adds no change there and reuses `ReferenceGrounding` read-only.

## Acceptance criteria (issue has three untick goals)

1. Read with AI result under its row, focus or scroll, aria-live kept.
2. Gap footer reworded (suggestion, not approved by a person, case and documents unchanged, next step).
3. Gap rows and AI reads link EPC, Survey, Design, Consent to official reference documents via reference ids and the law reader.

Evidence plan: unit tests (core and api), `test_accessibility_baseline`, `test_content_standard`, a Playwright proof against a local server seeded with the regulatory snapshot, a note under `docs/reference/research/`. Deployment to the demo apps is not part of a no-push local task; live-app proof is stated unproven unless an image is deployed.
