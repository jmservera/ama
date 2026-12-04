---
title: Issue 2600 round 3 details (2026-12-01)
ms.date: 2026-12-01
---

## Phase 1

`ai_tasks.priority_cite_instruction(sources)` returns a "Citable facts" heading (each cites entry copied exactly from the list under that case id) then one `CASE-ID: label; label` line per case, at most 14 labels each (same cap as `cite_instruction`). `Store.ai_priority` passes `prompt + ai_tasks.priority_cite_instruction(sources)` to `self.ai.run`. No `PROMPTS` or `CITATION_RULE` edit.

## Phase 2

Test in `src/core/tests/test_priority_validation_failure.py`: capture the prompt via a stub model, assert it contains labels of a listed case, and assert a reply citing those labels validates (`source: ai`).

## Phase 3

Run the new test, `test_ai_prompts_bounds`, `test_priority_order`, `test_priority_validation_failure`, the api AI tests, mypy (api, core) and ruff on changed files.
