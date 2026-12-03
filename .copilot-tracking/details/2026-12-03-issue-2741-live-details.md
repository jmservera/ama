---
title: Issue 2741 details - record-matched citations
description: Phase details
ms.date: 2026-12-03
---

* Phase 1, `src/core/src/zava_forward/core/ai_tasks.py`: after computing `matched` and `unresolved`, if the statement has no model citations, `unresolved` is empty and there are matches, `citations` = matches and `citation_basis` = `record_match`; model citations give `model`; otherwise `none`.
* Phase 2, `src/api/src/zava_forward/api/web/app.js`: when `citation_basis === "record_match"` show a note before the sources list; skip the matched block.
* Phase 3, `src/api/tests/test_ai_tasks.py`: extend the briefing item tests; add a store-path test and a UI guard marker.
* Phase 4: `unittest` for `test_ai_tasks`, accessibility baseline, content standard, core prompt-bounds/freeze tests; `ruff check`.
