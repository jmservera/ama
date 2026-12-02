# Issue 2739 changes

Tier FULL (src code change). `rpi-checks.py --all` is not run here (coordinator). Status: complete, local commit only, no push.

## Files

* `src/core/src/zava_forward/core/telemetry.py`: span attribute limit 16 to 64; `model_call` keeps a recorded generative or decision kind.
* `src/core/tests/telemetry_support.py`, `test_telemetry.py`, `test_chat_panel.py`: production limit in the fixture and three regression tests.
* `docs/reference/research/issue-2739-general-trace-2026-12-02.md`, `docs/reference/README.md`, `docs/reference/log.md`: evidence note, index, log.

## Validation

* `test_telemetry`, `test_chat_panel` (src/core): all pass except two pre-existing OTLP exporter import errors (same on baseline).
* `src/agents` suite: 13 failures/errors identical before and after.
* `ruff check` and `ruff format --isolated --line-length 100 --check`: pass. `mypy`: 12 pre-existing errors, none new.
* Disclosure: the `implement-start` witness notes source was already dirty (edits predate it).
* Throwaway `ca-probe-2739` was deleted.

## Criteria (the issue has no checklist; derived from the owner goal)

| Criterion | Status | Evidence |
| --- | --- | --- |
| Query App Insights for the conversation and find why no trace | Proven | Note F1 to F5: spans exist but lose identity; cause is `max_attributes=16` |
| Fix with regression tests, targeted tests and ruff | Proven locally | Tests above fail without the fix |
| Live trace for general after fix | Unproven | Unmerged branch not deployed to the demo; post-merge KQL in the note |
| Gap-check checked for model, tokens, agent id | Partly proven | Pre-fix spans keep agent name; model absent by design (`zf.model.kind none`); post-fix live unproven |
| Agent id registered (PR #2734) | Unproven | Infra merged 20:06Z; deployment not verified |
| Foundry portal view | Unproven | No portal session driven |
| Throwaway resource deleted | Proven | `az containerapp list` shows api, resident-demo, agents only |
