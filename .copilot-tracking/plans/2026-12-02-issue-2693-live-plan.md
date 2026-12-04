---
title: Issue 2693 live plan - grounding document popup
description: Plan for the role-scoped whole-document route and in-page reader
ms.date: 2026-12-02
---

## Objective

Deliver the sketch R1-R3 reader for the employee workbench: Employee assistant sources and specialist-finding citations open a shared in-page reader that shows the whole saved Markdown document for the exact saved version, safely rendered, with Copy document, persistent Close, Escape, focus return and a verified-or-stated cited-passage marker. Desktop only; synthetic demo.

Tier: FULL (src code changes). The local `rpi-checks.py --all` run is left to the coordinator.

## Phases

* Phase 1 core: `LawStore.document(pid)` re-reads the saved blob, verifies the recorded SHA-256, re-splits it with the shared provision splitter and returns text, metadata and a verified cited line range or a stated reason. Failure types: unknown id (KeyError), unverifiable copy (new `SnapshotIntegrityError`).
* Phase 2 api: `GET /api/law/documents/{provision id}` behind the existing `law` role scope and `law_lock`; 404 unknown, 409 failed verification with recovery text, 503 blob read failure; guard existing title and caveat fields; add the route to the list-export inventory.
* Phase 3 web: new `grounding-reader.js` and `grounding-reader.css`: native modal `<dialog>` (no authored `position:fixed`), Markdown-to-DOM renderer using only `createElement`/`textContent`, request lifecycle with abort and sequence guard, states Loading, Ready, Limited, Unavailable, Copied, Copy failed, focus return to opener. Entry points: `chat-widget.js` sources become a "Read saved document" button for `reference/` ids; `assistants.js` finding citations likewise; `chat.js` passes the reference id.
* Phase 4 tests: core document tests (binding, hash tamper, mapping verified and refused), api route tests (role, 404, 409, version binding), node-run renderer safety tests, existing baseline and content-standard tests with the new file registered, scenario manifest SHA if a browser check script changes.
* Phase 5 evidence: Playwright run against a local synthetic server (screenshots, no credentials), live app check through the existing login when reachable, research note criterion table.

## Decisions on open items

* U1: provision id is the version binding; the route verifies the blob hash. Resolved in code.
* U2: same `law` role scope as the existing provision route; no new fields beyond register metadata. Resolved in code.
* U3: unprovable for the demo (source-owner decision); the reader states "Saved reference copy" and never claims a complete instrument. The demo owner decision removes DPO/Legal approval from scope.
* U4: mapping is accepted only on exact text and hash match of the re-split provision; otherwise the reader says the location could not be verified and offers no return action.
* U5, U6: A1-A7 implemented as proposed (desktop); person-run assistive technology testing is out of scope by owner decision; engineering keyboard and focus checks are run in Playwright and are not conformance claims.
