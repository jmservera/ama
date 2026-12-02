---
title: Issue 2693 live phase details
description: File-level details for the grounding document popup
ms.date: 2026-12-02
---

## Files

* `src/core/src/zava_forward/core/lawstore.py`: shared `_split` generator with line offsets; `split_provisions` unchanged in output; `SnapshotIntegrityError`; `LawStore.document`.
* `src/api/src/zava_forward/api/server.py`: route `/api/law/documents/{id}`.
* `src/api/src/zava_forward/api/web/grounding-reader.js` and `.css`, `index.html` includes, `chat-widget.js`, `chat.js`, `assistants.js`.
* Tests: `src/core/tests/test_lawstore_document.py` (or the existing lawstore test location), `src/api/tests/test_grounding_reader.py`, `test_list_export_inventory.py`, `test_content_standard.py` AUDITED_FILES.
* Browser check: `src/api/checks/grounding_reader_browser_check.py`; update the recipe SHA-256 only if the owner manifest lists it (check `scenario-manifest.json`).

## Response shape

`{id, source_id, version, latest_version, title, heading_path, authority_type, status, effective, retrieved, review_status, completeness, caveats, official_url, content_hash, text, cited: {ordinal, heading_path, start_line, end_line} | null, cited_reason, notice, output_guard}`. Line numbers are 0-based indexes into `text.split("\n")`, inclusive.

## Renderer subset

Headings (levels 1-6), paragraphs, bullet and ordered lists, block quotes, fenced code, pipe tables, horizontal rules, emphasis, strong, inline code, links. Raw HTML stays literal text. Link targets are `https:` only and open in a new tab with `rel="noopener noreferrer"`; images are rendered as their alt text; anything else stays text. YAML frontmatter, if present, is shown as a preformatted block so wording is never dropped.
