# Changes: issue 2828 live baseline fix (2026-12-04)

Status: implemented and validated locally. Refs #2828. Tier FULL (src changed); the coordinator runs the gate.

## Files

* `src/core/src/zava_forward/core/reference_grounding.py`: `LAW_REQUIRED_ROLE`, `law_timescale_request`.
* `src/core/src/zava_forward/core/chat_panel.py`: user-turn timescale request after the citation hint, counted in the input budget.
* `src/core/tests/test_awaabs_law_answer_2828.py`: regression tests.
* `docs/reference/research/2026-12-04-issue-2828-live-338-evidence.md`, index and log entries; original RPI records under `docs/reference/research/reports/2026-12-04/issue-2828-live-338/`.

## Divergence

A prototype of the fix was written during research and reverted; the same patch was re-applied after the implement-start witness. `unsupported_claims` was not loosened.

## Validation

* Core 139 tests and api 105 tests pass; ruff clean; mypy shows only the 3 errors that exist without this change.
* Live model through the full panel locally: before 0 of 3 generative, after 6 of 6 with all three timescales and 1 model call.
* Not done: deployment (no production change allowed), `rpi-checks.py --all`.

## Per-criterion table

| Criterion | Proven? | Evidence |
| --- | --- | --- |
| Case page x3, generative answer, source check pass | Locally proven; live unproven | 3 of 3 local with the live model; revision 338 fails 3 of 3 until deployed |
| Home page x3, generative answer | Locally proven; live unproven | 3 of 3 local |
| 1 model call | Proven | model_calls 1 locally and live |
| 10 working days, 5 working days, 24 hours stated | Locally proven; live unproven | local runs and regression test |
| Each cited | Locally proven | citations name Awaab's Law provisions |
| Conversation id | Proven | CT- ids on all six live runs |
| Alert rows cause | Identified; count not cleared | 33 spend-held + 13 financial-held from App Insights; ages out |
| Latency, duplicate Resident decision line | Unproven | not examined |
