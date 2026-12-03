# Issue 2737 changes (2026-12-02)

Refs #2737. Tier FULL (src code changed); `rpi-checks.py --all` was not run, per the brief. No deploy, no push.

## Files

* `src/core/.../chat_demo_meter.py`: chat bounds (6 calls, depth 2), `ensure_assistant`.
* `src/core/.../assistants.py`: seeds a spend authority for every capability.
* `src/core/.../chat_routing.py`: up to three agents per question.
* `src/core/.../chat_panel.py`: 100 questions per thread, `_consult` fan-out, merged parse, partial-failure note.
* `src/api/.../web/chat.js`: depth copy.
* Tests: `test_chat_panel.py`, `test_chat_routing.py`, `test_chat_demo_meter.py`.
* Research: `docs/reference/research/issue-2737-chat-limits-2026-12-02.md`, index and log.

## Validation

* api: `test_chat_panel test_assistants test_accessibility_baseline test_content_standard test_chat_widget_focus`: 330 tests OK (75 skipped).
* core `-k chat -k meter -k assistant -k consumption`: 463 tests, one failure (`test_demo_runs_from_this_worktree_without_inputs`, a subprocess without `PYTHONPATH`; environmental, unrelated). agents `-k dispatch`: 27 OK.
* ruff check passes. Format passes on changed files except `assistants.py`, which was already unformatted before this change.
* mypy in `src/core`: 12 errors, identical to the baseline (tests and optional OTel stubs).

## Per-criterion table

| Criterion | Status |
| --- | --- |
| C1 Longer conversations (100 turns) | Proven (unit) |
| C2 Several sub-agents per question | Proven (unit) |
| C3 Caps raised, budget and safety guards kept | Proven (unit) |
| C4 Telemetry kept | Partly proven: spans per sub-agent in code; unproven live (no deploy) |
| C5 Failed live calls explained | Proven (App Insights and console logs, research note) |
| C6 Cause fixed | Unit-proven; unproven live (no deploy authorised) |
| C7 Regression tests, ruff, local commit | Proven |
