---
title: Issue 2741 briefing record-matched citations
description: Local proof of record-matched citations on AI briefing items, with a per-criterion proven and unproven table
ms.date: 2026-12-03
---

Scope: the synthetic demo, desktop only. Refs #2741. Starting evidence is finding 1 of the live verification on revision 0000313 (commit `3d92af5de3`, `docs/reference/research/issue-2741-live-verify-2026-12-03.md` in the sibling worktree `issue-2741-live-20261203T002443Z`): the model cited 0 of 3 statements and `matched_sources` held 10, 4 and 1 record facts.

## Change

* `ai_tasks.briefing_items` now sets `citation_basis` on each item. With no model citation, no unresolved flag and at least one record match, the matches become the item's `citations` and the basis is `record_match`. A model citation gives `model`; a statement the record contradicts (unresolved flag) keeps its matches apart and gets `none`.
* Top-level `verified`, `citations`, the review record and the frozen briefing prompt are unchanged, so an item with only record matches is still an unverified draft.
* `app.js` labels record-matched sources ("The AI did not cite these ... A match does not show the statement is correct.") and no longer repeats them in the separate matched block.

## Validation

* `src/api`: `test_ai_tasks`, `test_accessibility_baseline`, `test_content_standard`, `test_briefing_hax_states`, `test_app_js_notices_content`: 162 tests OK.
* `src/core`: `test_heldout_eval`, `test_ai_prompts_bounds`, `test_task_contracts`, `test_ai_eval`, `test_human_review_effectiveness_223`, `test_demo_release`: 70 tests OK (freeze tests green).
* `ruff check` clean; `mypy` in `src/api` clean; `mypy` in `src/core` reports 3 errors in 2 files, none in `ai_tasks.py`.
* No live run: a redeploy and briefing release re-authorisation are not authorised for this task (no production changes). No Azure resource was created.

## Per-criterion table

| Criterion (issue 2741) | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live before this change; unchanged by it | live note (3 statements, `dropped_uncited` 1); `test_ai_briefing_drops_greeting...` OK |
| Each item cites its sources with openable references | Proven locally, unproven live | new tests assert record-matched `citations` and `citation_basis`; case links unchanged; live after-state needs redeploy |
| Content matches case data | Unproven | contradicted statements stay flagged and uncited (test); live model wording varies per call |
| Regression tests | Proven | two new or extended tests in `test_ai_tasks.py` plus UI guard marker |
| Telemetry keeps working | Proven live before this change; telemetry code untouched | live note App Insights table; core telemetry unchanged |
