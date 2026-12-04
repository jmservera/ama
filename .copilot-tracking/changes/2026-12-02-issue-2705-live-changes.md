# Changes: issue 2705 documents tab UX

Tier FULL (src changes); complete gate left to the coordinator. No push.

## Files

* `src/core/src/zava_forward/core/reference_grounding.py`: `DOCUMENT_KIND_TOPICS`, `document_references`.
* `src/api/src/zava_forward/api/server.py`: `App.references`; read-doc and gap-check add `references`.
* `src/api/src/zava_forward/api/web/app.js`: row-anchored result, focus, wording, reference links.
* `src/api/checks/documents_tab_browser_check.py`: new Playwright check (no change to the workbench recipe, so the scenario manifest SHA is unchanged).
* Tests: `src/api/tests/test_gap_check.py`, `src/core/tests/test_reference_grounding.py`.
* Knowledge base: `docs/reference/research/issue-2705-live-2026-12-02.md`, evidence screenshots, index and log.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| 1 Read with AI result under its row, focus or scroll, aria-live kept | Proven locally | documents_tab_browser_check; case_journey check |
| 2 Gap footer wording (AI estimate, not approved, case unchanged, next step) | Proven locally | browser check text assertions; screenshot |
| 3 Gap rows and AI reads link EPC, Survey, Design, Consent to official references | Proven locally | api test, core test on real corpus, browser check opens reader |
| Web gates: web-design-guidelines, accessibility baseline, content standard | Baseline and content tests pass; guideline review by me, not an assistive-technology test | test run |
| Live demo app shows the change | Unproven | no image deployed; no push allowed |
