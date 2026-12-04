---
title: Issue 2600 round 3 plan (2026-12-01)
ms.date: 2026-12-01
---

* [x] Phase 1: add `ai_tasks.priority_cite_instruction(sources)` and append it to the priority prompt in `Store.ai_priority`.
* [x] Phase 2: add a test proving the prompt lists each case's labels and a model reply copying them validates; keep existing priority tests green.
* [x] Phase 3: targeted core and api tests, mypy, ruff.
* [x] Phase 4: research note, index, log; changes record with per-criterion table; review; commit.

Details: `.copilot-tracking/details/2026-12-01/issue-2600-live-r3-details.md`. Tier FULL (src change in the AI priority path); no gate-tool, dependency or Azure change.
