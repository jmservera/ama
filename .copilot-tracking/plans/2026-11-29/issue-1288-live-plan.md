---
title: Issue 1288 live plan
ms.date: 2026-11-29
---

Tier: FULL (src changes); coordinator owns the full gate. Details: `.copilot-tracking/details/2026-11-29/issue-1288-live-details.md`.

* [x] Phase 1: live walkthrough and evidence capture; revert env.
* [ ] Phase 2: `Assistants._migrate_with_backoff` (3 retries, 1/2/4 s, write-lock only) plus cause-only error log; tests in `src/api/tests/test_assistants.py`.
* [ ] Phase 3: research note r16, index, log entry.
* [ ] Phase 4: one review, local commit.
