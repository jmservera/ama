# Research: issue 2311 per-task data contracts (live run 2026-11-30)

Research disposition: executed. Planning Readiness: Ready.

## Findings

* `src/core/src/zava_forward/core/task_contracts.py` already declares 13 contracts (purpose, audience, field type and length, prohibited content, rationale); `ai_prompts.render`, `assistants`, `chat_panel`, `aftercare` call `enforce`; `ai.py` scans the final prompt with `prohibited_in`.
* `tests/test_task_contracts.py` covers undeclared field, prohibited content, type/length and permission.
* Gap: `ai_registry.is_registered` does not require a contract, so a registered task without a contract would dispatch (`Ai.text` checks only registration, then `prohibited_in` returns None for an uncontracted task). The criterion "registry declares the contract for every AI task" is only checked by a test, not enforced at dispatch.
* Prior note `docs/reference/research/issue-2311-task-contracts-2026-11-23.md` says builders are not routed; the grep above shows they are.

## Decision

Fail closed: a task with no data contract is not registered (`missing_fields` reports `data_contract`), so no model call occurs. Add a focused refusal test.

## Acceptance criteria baseline

All four criteria hold in code and tests on main; this run adds enforcement for the first. No live Azure proof is applicable (code only).
