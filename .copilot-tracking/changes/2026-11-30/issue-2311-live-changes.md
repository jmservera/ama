# Changes: issue 2311 (2026-11-30)

Status: implemented. Tier: FULL classification (src change); full gate left to the coordinator.

## Source changes

* `src/core/src/zava_forward/core/ai_registry.py`: `missing_fields` reports `data_contract` when a task has no entry in `task_contracts`, so `is_registered` is false and `Ai.text`, `bounded_ai`, agent dispatch refuse (fail closed).
* `src/core/tests/test_task_contracts.py`: `test_task_without_a_contract_is_not_registered`.

## Validation

* `test_task_contracts.py`: 12 tests OK. Related ai, assistants, chat panel, aftercare tests: 151 OK. ruff check and format clean. `python3 -m mypy` shows 3 pre-existing errors in telemetry.py and synthetic/device_provision.py, none in changed files.
* Hosted CI was not observed; no push (brief).

## Acceptance criteria

| Criterion | State | Evidence |
| --- | --- | --- |
| Registry declares the contract for every existing AI task | Proven | `test_every_registered_task_declares_a_complete_contract` (13 tasks); now enforced at registration by the new test |
| Undeclared field or prohibited content refused in a test | Proven | `test_undeclared_field_is_refused`, `test_prohibited_content_is_refused_without_echo`, `test_final_prompt_text_with_prohibited_content_is_not_dispatched` |
| User permission alone does not satisfy the contract | Proven | `test_user_permission_alone_does_not_satisfy_the_contract` |
| DPO and Legal approval is not claimed | Proven (negative claim) | `test_contract_does_not_claim_approval`; stays under #121, not proven or claimed here |

Live Azure and browser proofs were not applicable: all criteria are code and unit-test behaviour.
