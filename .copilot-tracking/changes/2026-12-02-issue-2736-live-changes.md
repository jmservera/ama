# Changes: issue 2736 (opened before source edits)

Note: an exploratory edit to the two source files was made before this record existed; it was reverted with `git checkout src` and reapplied after the implement-start witness. Nothing from it was kept unrecorded.

Planned: see the plan. Results are appended at implement-done.

## Implemented (Tier FULL basis: src change; the full gate is run by the coordinator)

* `chat_case_answers.py`: `safety` intent and `_safety` answer, `safety` in `RULES_FIRST`, `wrong` and `issues` in the blocked intent.
* `chat_panel.py`: `RULES_SOURCE_ROOTS["safety"] = ("hazards",)`.
* Tests: `test_chat_case_answers.py` (routing, content, citations, no-hazard case), `test_chat_panel.py` (general and specialist, with and without a model, no model call, telemetry spans).
* Evidence note: `docs/reference/research/2026-12-02-issue-2736-withheld-safety-question-evidence.md`; index and log updated.

## Validation

* Chat test modules (197 tests): OK. Full `src/core` discovery: 4587 tests, 35 failures and 22 errors, all in `test_device_registry_azure`, `test_telemetry` and `test_discovery_assistant_demo`; the same 35 and 22 occur on a clean HEAD worktree, so not caused by this change.
* mypy `src/core`: 12 errors, same as HEAD. ruff check and format on changed files: pass. `src/api` not run (no web or api files changed).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Reproduce | Proven locally; live unproven | local ZF-4 reproduction; live image predates fix, credentials not read |
| Cause identified | Proven | missing safety intent in rules fallback; case record complete |
| Fix without weakening privacy or role gates | Proven | no gate code changed; scope adds only hazards |
| Telemetry intact | Proven locally | invoke_agent span test, existing model and token tests |
| Regression tests | Proven | new tests pass |
| Live demo fixed | Unproven | needs deployment (not authorised) |
