---
title: Issue 2693 live changes record
description: Changes, divergences and per-criterion proof table for the grounding document popup
ms.date: 2026-12-02
---

## Status

Implementation complete. Tier FULL because `src/` code changed (basis: new authenticated API route and a new web surface); the complete gate `rpi-checks.py --all` was not run, by instruction. Hosted CI was not observed (no push).

## Changes

* `src/core/.../lawstore.py`: `_split` with line ranges, `SnapshotIntegrityError`, `LawStore.document` (hash-verified, mapping accepted only on matching heading path, text and hash).
* `src/core/.../reference_grounding.py`: `DISPLAYABLE_SOURCES`, `LINK_HOSTS`.
* `src/api/.../server.py`: `GET /api/law/documents/{pid}` (role scope, allowlist 403, 409, 503, 404), `_guard_law_document`.
* `src/api/.../web/`: `grounding-reader.js`, `grounding-reader.css`, entry points in `chat-widget.js`, `chat.js`, `assistants.js`, `index.html`.
* Tests: `test_lawstore.py` (`DocumentTests`, route test), `test_grounding_reader.py`, `test_list_export_inventory.py`, `test_content_standard.py` audited list; `src/api/checks/grounding_reader_browser_check.py`.
* Evidence: `docs/reference/research/2026-12-02-issue-2693-grounding-document-popup-evidence.md`, index row and log entry.

## Divergences

* The browser check opens the reader from an injected `GroundingReader.button`, not from a model answer, because local answers do not reliably cite saved documents; the wiring itself is covered by static and node tests.
* `tests.test_assistant_panel_a11y_159` has one failure that also fails on `HEAD`.
* `src/core` mypy reports 3 errors identical to `HEAD`.
* No live deployment; the demo image predates the branch.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| R1 popup, scroll, copy, easy close | Proven (local) | Browser check, screenshots |
| R2 Markdown rendered safely | Proven (local) | `test_grounding_reader` |
| R3 whole saved document at cited passage | Proven (local) | `DocumentTests`, screenshot |
| U1 version-specific authorised read with checked binding | Proven (local) | Route and document tests |
| U2 no widening of role or source | Proven (local) | Route test |
| U3 source owner confirms display and copy | Unproven | Needs named source owner |
| U4 cited-passage mapping or stated limit | Proven (local) | Matching and mismatch tests |
| U5 owner confirms A1-A7 | Unproven | Owner action |
| U6 accessibility validation | Partly proven | Baseline tests and keyboard checks; person-run assistive-technology testing not needed for the demo |
| Live demo behaviour | Unproven | Deployed image predates the branch |
