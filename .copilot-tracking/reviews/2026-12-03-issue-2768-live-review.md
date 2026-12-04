---
title: Issue 2768 review
ms.date: 2026-12-03
---

Review executed once after implementation. Outcome: conformant locally; open items routed to later work.

Boundary: `assistants.py` listing change, the new test, the evidence note, index and log.

Checks

* Permission, role-scope and case-scope filters are unchanged; only `ORDER BY` and the cursor predicate changed.
* Cursor stays a 64 character hex id, so the web client, CSV export (`all_proposals`) and the reset script work unchanged; the test suites above confirm it.
* Accepted limitation: a row that changes state between two page reads can be skipped or repeated in that read.
* Evidence claims in the note match the recorded queries; unproven items are marked unproven.

Routed later work: deploy and re-run the live queue check (C2, C6); log the malformed-reply rule (C4); fresh ready demo rows on non-baseline cases (C3); appoint the RAI task owner (OQ-017).
