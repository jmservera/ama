---
title: Issue 2741 live changes record
description: Changes, validation and per-criterion proof table for the My Cases briefing fix
ms.date: 2026-12-02
---

## Status

Implementation complete locally. Nothing pushed, no deploy.

## Files changed

* `src/core/src/zava_forward/core/ai_prompts.py`: briefing prompt forbids greeting, introduction and closing; one sentence per case.
* `src/core/src/zava_forward/core/ai_tasks.py`: `briefing_facts`, `briefing_items`; `finish` and `run_text_task` shape items before the review record is written.
* `src/core/src/zava_forward/core/store.py`: richer facts line, `items=True`, rules `case_refs`.
* `src/api/src/zava_forward/api/web/app.js`: per-item case links, matched sources, unchecked-wording note, empty state.
* `src/api/tests/test_ai_tasks.py`: four briefing tests and a UI source guard.
* `docs/reference/research/issue-2741-briefing-live-2026-12-02.md`, `docs/reference/README.md`, `docs/reference/log.md`.
* Evidence under `.copilot-tracking/evidence/2026-12-02-issue-2741/`.

## Validation

* `src/api`: `tests.test_ai_tasks`, `test_accessibility_baseline`, `test_content_standard`: 147 OK.
* `src/core` targeted: 294 run, 2 pre-existing `test_telemetry` errors (same with the change stashed); full core suite not completed (1500 s cap).
* `ruff check` on changed Python passes; `mypy` src/api clean; src/core 12 pre-existing errors, unchanged by the change.
* `checks.employee_briefing_browser_check` passes; `render_check.py` passes (screenshot `after-render-items.png`).
* Not run: `rpi-checks.py --all` (forbidden), live redeploy and live re-check (not authorised).

Tier: FULL basis (src change); the coordinator runs the gates. This task ran targeted checks only.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven locally, unproven live | Tests and rendered check; live runs the old revision |
| Each item cites sources with openable references | Proven locally, unproven live | `case_refs` links and `matched_sources` in render check and tests |
| Content matches case data | Proven locally for figure and safety checks, unproven live | `briefing_items` flags unsupported figures; live model wording not re-run |
| Regression tests | Proven | `src/api/tests/test_ai_tasks.py` |
| Telemetry keeps working | Partly proven | Telemetry code unchanged; no live App Insights check |
