---
title: Issue 2693 live research - grounding document popup
description: Evidence for the version-specific whole-document read route and in-page reader
ms.date: 2026-12-02
---

## Scope and disposition

* Task: issue #2693, grounding document popup reader (employee workbench, desktop only, synthetic demo).
* Research disposition: executed. Planning Readiness: Ready.
* Disclosure: the first code orientation reads (sketch, issue body, lawstore, reference_grounding, server law route, chat.js, assistants.js) happened before the `research-open` witness call; the witness records only the call time.
* Sketch: `.copilot-tracking/ux-artifacts/zava-forward/grounding-document-popup/sketch-structure.md` (R1-R3, A1-A7, U1-U6).

## Findings

* F1 (U1 binding). A provision id has the form `{source_id}@v{version}#{ordinal}` (lawstore `_seed`). It binds source, saved version and provision ordinal. `reg_version` keeps `blob_path` and `content_hash`; `LawStore.verify_snapshot` already compares the blob hash to the recorded hash. No method returns the whole saved file today.
* F2 (U1/U2 role scope). `/api/law/*` GET routes require `projection.allowed(u, "law")`; the contractor role GET list excludes `law`, employee roles include it. A new `/api/law/documents/{pid}` route inherits the same check, so it does not widen role access. The ReferenceGrounding excerpt link is `/api/law/provisions/{id}` (provision only).
* F3 (U3). Only sources in the seeded register can be read, and only the stored copy; no live legal-currentness claim. The reader keeps the existing notice and recorded caveats. Source-owner confirmation of "displayable and copyable" cannot be obtained for the demo (see changes record).
* F4 (U4 mapping). `split_provisions` splits at headings (levels 1-4), skipping frontmatter, and stores `body.strip()` with the heading path. Re-running the same split over the verified blob with line offsets lets the server confirm that the ordinal's body matches the stored provision text and hash. If the blob hash, provision text or heading path does not match, the route returns no cited location and a stated reason (no guessing).
* F5 (entry points). Employee assistant: `chat-widget.js` `message()` lists sources as plain `li` text and `chat.js` `sourceLine` builds the text with id `reference/<provision id>` and `source_kind` `regulatory-reference`. Specialist findings: `assistants.js` `assistantProposal` prints `f.citations.join(", ")`. Regulatory alert sources (`chat.js` `regulatorySources`) link to the provision JSON in a new tab.
* F6 (rendering). No Markdown renderer exists in the web bundle. A small in-house renderer that builds DOM nodes with `textContent` (never `innerHTML` of source text) satisfies A5: no raw HTML, scripts, forms or remote media; only `https:` links to allowed hosts, others stay as text.
* F7 (overlay lineage). `app.js` expanded-map overlay restores prior focus on close; the reader copies that pattern (dialog, Escape, persistent Close, focus return).

## Acceptance evidence plan

The issue has no ticked list; the criteria are R1-R3 and U1-U6 of the sketch. Each is proven by unit tests, a Playwright run against a locally served synthetic demo and, where the live demo app is reachable with the existing login, a live run. The per-criterion table is in the changes record.
