---
applyTo: '.copilot-tracking/changes/2026-12-03-issue-2736-live-verify8-changes.md'
---

# Plan: assistant GET routes read without the write lock

Task 2736-verify8, tier FULL (src change; the coordinator runs the gate). Details: [details](../details/2026-12-03-issue-2736-live-verify8-details.md).

* [x] Phase 1: live verification of PR 2758 on revision 0000320 and sibling-angle research
* [ ] Phase 2: `authorize_user`, `registry` and `detail` in `assistants.py` read first, with a locked fallback
* [ ] Phase 3: focused tests in `src/core/tests/` (no write transaction on a plain GET; fallback on a skipped revocation or a demo admission)
* [ ] Phase 4: targeted core and api tests, ruff, mypy; research note, index and log
