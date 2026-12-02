---
title: Grounding document popup evidence (issue 2693, 2026-12-02)
description: Per-criterion proof for the in-page grounding document reader, with local commands, screenshots and the live-demo limit
ms.date: 2026-12-02
---

Refs #2693. Synthetic demo, desktop only, owner decisions of 2026-11-18. Source sketch: `.copilot-tracking/ux-artifacts/zava-forward/grounding-document-popup/sketch-structure.md`.

## What was built

* `GET /api/law/documents/{pid}` in `src/api` returns the whole saved copy of one reference document. It sits inside the existing `law` role scope, serves only sources on the reference-grounding allowlist, and verifies the stored copy against its recorded SHA-256 before returning anything (403, 409, 503 and 404 paths are tested).
* `LawStore.document` (`src/core`) maps the cited provision to a line range only when re-splitting the verified copy reproduces the same heading path, text and hash. Otherwise it returns no range and a reason.
* `grounding-reader.js` and `.css` render Markdown with DOM `textContent` only (no HTML parsing, images become text, links must be https on an allowlisted host), in a native modal `<dialog>` with a Close button, Escape, focus return, Copy document, Return to cited passage and Open official source. Entry points are the Employee assistant source list and specialist finding citations.

## Local commands and results

| Command (from `src/api` unless noted) | Result |
| --- | --- |
| `PYTHONPATH=src:tests:../core/src:../agents/src:../core/tests:../agents/tests python3 -m unittest tests.test_lawstore tests.test_grounding_reader tests.test_content_standard tests.test_accessibility_baseline tests.test_list_export_inventory -q` | 113 tests, OK, 14 skipped (database-backed variants) |
| `src/core`: `PYTHONPATH=src:tests python3 -m unittest tests.test_reference_grounding -q` | 18 tests, OK |
| `PYTHONPATH=.:src:../core/src:../agents/src python3 -m checks.grounding_reader_browser_check` | All PASS lines below |
| `PYTHONPATH=../core/src:../agents/src python3 -m mypy` | Success, no issues in 394 files |
| `src/core`: `python3 -m mypy` | 3 errors, identical to `HEAD` (missing opentelemetry stub, unused ignore); none in changed files |
| `python3 -m ruff check` (core, api checks) | All checks passed |
| `tests.test_assistant_panel_a11y_159` | 1 failure (`Outcome: answer` not found), identical on the stashed `HEAD`; not caused by this change |

Browser check output (Playwright Chromium, 1280x900, real server on loopback, synthetic data, seeded law store):

* PASS saved reference sources are available
* PASS rendered document has no script, form, image or frame
* PASS focus moves inside the reader
* PASS copy document puts the document text on the clipboard
* PASS Escape returns focus to the opener
* PASS Close returns focus to the opener
* PASS no uncaught page errors
* PASS no remote media requested while reading

Screenshots: [reader open at the cited passage](./grounding-popup-2693/reader-open.png), [after Copy document](./grounding-popup-2693/reader-copied.png), [unavailable state](./grounding-popup-2693/reader-unavailable.png). The header and Close button stay visible while the body scrolls.

## Live demo

The live app `ca-cutover-test-demo-api` runs image `zava-forward-api:00d064f81`, built before this branch. An unauthenticated probe returned 200 on `/healthz` and 401 on `/api/law/documents/...` (the platform sign-in layer answers first). Deploying the branch is a change to the live demo that this task does not authorise (local commit only, no push), so no live proof of the new route or reader exists. Sign-in credentials were not read.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| R1 popup over the employee interface, scroll, copy, easy close | Proven locally | Browser check, screenshots |
| R2 Markdown rendered as HTML | Proven locally | `test_grounding_reader` (blocks, inline, tables, code, frontmatter), screenshot |
| R3 whole saved document, opening at cited passage | Proven locally | `DocumentTests`, browser screenshot with cited marker |
| U1 authorised, version-specific read operation with checked binding | Proven locally | Route test (id binds source, version, ordinal; hash verified; tamper returns 409) |
| U2 available to signed-in employee without widening role or source | Proven locally | Route test (role gate, allowlist 403) |
| U3 source owner confirms display and copy | Unproven | Needs the named source owner; mitigated by allowlist and saved-copy notice |
| U4 reliable cited-passage mapping or a stated limit | Proven locally | `test_cited_passage_is_marked_only_when_it_matches_whole_blocks`, mismatch tests show the Limited state |
| U5 owner confirms A1-A7 | Unproven | Owner confirmation, outside this work |
| U6 accessibility validation | Partly proven | Focus return, Escape and baseline tests pass; person-run assistive-technology testing is not needed for the demo by owner decision |
| Live demo behaviour | Unproven | Deployed image predates the branch |
