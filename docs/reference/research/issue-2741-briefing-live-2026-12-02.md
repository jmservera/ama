---
title: Issue 2741 My Cases briefing live evidence
description: Live defects in the AI briefing on the demo, the fix and a per-criterion proven and unproven table
ms.date: 2026-12-02
---

Scope: the synthetic demo, desktop only, programme manager sign-in (owner decisions 2026-11-18). Credentials were read at runtime and not recorded. Evidence files sit under `.copilot-tracking/evidence/2026-12-02-issue-2741/`.

## Live defects (before the fix)

Source: `before-briefing-default.json`, `before-briefing-workflow.json`, `before-cases.json` and `before-briefing.png`, captured from `ca-cutover-test-demo-api` with Playwright.

* The AI briefing returned "Good morning." as statement 1, with no citations.
* Three further statements each merged several cases, one was garbled and some had stray commas. Only 5 of the 8 summarised cases were mentioned.
* Every statement showed "Sources used (0)". The model cited bare case ids, which the citation resolver rejects, so the draft was unverified and "Use this draft" was disabled.
* The figures quoted (372, 253, 217, 215 and 116 days) matched the case data. The wrongness was structure: merged cases, a wrong person ("Karen Lawson" is the waiting-on contact, not the resident), and missing cases.
* The rules path (`?mode=workflow`) returned three items with resolved citations and no greeting, so the defect was specific to the AI path.

## Fix

* `ai_prompts.py`: the briefing prompt forbids greeting, introduction and closing, and asks for one sentence per case in order.
* `ai_tasks.py`: `briefing_facts` and `briefing_items` drop any statement that names no case and cites no source, derive `case_refs` from case ids, add server-matched `matched_sources` (kept apart from the model's own citations) and flag days figures or safety claims the case data does not support. Shaping runs before the review record is written, so the record equals the displayed text.
* `store.py`: the facts line carries id, address, resident, stage, days in stage and open safety issues; rules items carry `case_refs`.
* `app.js`: each item shows "Open case" links, matched sources, a note when the wording cited no checked source, and an empty-state message.
* Top-level `verified`, `unresolved` and review gating are unchanged. Telemetry code was not edited.

## Validation

* `src/api` `tests.test_ai_tasks`, `test_accessibility_baseline`, `test_content_standard`: 147 tests OK (JSON and SQL store variants).
* `src/core` targeted run (prompt bounds, statement sources, bounded AI, chat panel, telemetry, consumption, release and others): 294 run, 2 errors, both in `test_telemetry` (`opentelemetry` has no attribute `exporter`) and identical with the change stashed. The full core suite exceeded the 1500 s cap and was not completed.
* `ruff check` on the changed Python files passes. `mypy` in `src/api` is clean; `mypy` in `src/core` reports 12 errors in 4 files, the same 12 without the change.
* `python3 -m checks.employee_briefing_browser_check` passes on a synthetic loopback server (Chromium 156), covering the existing briefing scope and reflow checks.
* `render_check.py` (local Chromium, synthetic loopback, stubbed model output) passes: no greeting item, two items, one open-case link each (`#/case/...`), matched sources labelled, cited source shown, the wrong 99-day figure flagged, empty state shown, no JavaScript errors. Screenshot: `after-render-items.png`.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven locally, unproven live | Unit tests and the rendered check; the live demo still runs the old revision |
| Each item cites sources with openable references | Proven locally, unproven live | `case_refs` links and `matched_sources` in the render check and tests |
| Content matches case data | Proven locally for figure and safety checks, unproven live | `briefing_items` flags unsupported days figures; model wording on the live service not re-run |
| Regression tests | Proven | New tests in `src/api/tests/test_ai_tasks.py` (briefing items, flagged figure, rules `case_refs`, UI guard) |
| Telemetry keeps working | Partly proven | Telemetry code unchanged; the 2 `test_telemetry` errors are pre-existing; no live App Insights check was made |

## Why the live after-state is unproven

A redeploy is not authorised by the brief. The prompt text is part of the release binding hash (`ai_registry.legacy_binding` includes `prompt_version`), so after deployment the briefing release must be re-authorised or the service falls back to rules. No bypass was added.
