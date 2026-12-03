---
title: Issue 2768 phase details
ms.date: 2026-12-03
---

Phase 1: in `src/core/src/zava_forward/core/assistants.py`, add rank constants and replace `ORDER BY id` and `id>?` with rank-then-id keyset paging. Rank map: ready 0, pending and leased 1, other 2, stale 3, failed 4, disabled 5.

Phase 2: add `test_listing_leads_with_ready_and_pages_by_rank` to `test_assistants.py`: seed tasks in several states, assert first page order and no overlap or loss across pages.

Phase 3: validation, docs index and log, changes and review records.
