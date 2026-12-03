---
title: Issue 2736 briefing writes details
ms.date: 2026-12-03
---

## Phase 1

* `finish(..., run_audit=False)`: in `publish`, before `add_record`, when `run_audit`, call `store.audit(user["email"], "ai_run", "-", "<task> source=<s> model=<m> verified=<v>")` with the shown source, model and verified flag. In the financial hold branch, queue the same line with the held values before its `store.save()`.
* `run_text_task(..., run_audit=False)` forwards it. `Store.briefing` passes `run_audit=True` and no longer calls `self.audit` itself.

## Phase 2

* In `src/api/tests/test_assistant_release.py` (`TaskReleaseRecord`): trace `BEGIN IMMEDIATE` on a miss; assert exactly one write transaction carrying the `ai_record` and `ai_run` audit rows.

## Phase 3

* `src/core`: ruff, mypy; `src/api`: the test module plus the AI task tests.
