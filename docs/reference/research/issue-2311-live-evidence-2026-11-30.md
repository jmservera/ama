---
title: Issue 2311 per-task data contracts live-run evidence
ms.date: 2026-11-30
---

## Scope

Re-proof of #2311 (Refs #121, #107) for the synthetic demo. All criteria are code and unit-test behaviour, so no live Azure or browser proof applies; no Azure resource was changed.

## Result

* The contract registry and enforcement existed on main (see [the 2026-11-23 note](issue-2311-task-contracts-2026-11-23.md)). That note's limit that assistant, chat and concern-pack builders are not routed through `enforce` is out of date: `assistants.py`, `chat_panel.py` and `aftercare.py` now call `task_contracts.enforce`.
* New: `ai_registry.missing_fields` reports `data_contract` for a task with no contract, so it is not registered and gets no model call.
* Evidence command, from `src/core`: `PYTHONPATH=src:tests python3 -m unittest tests/test_task_contracts.py` gives 12 tests, OK; 151 related tests OK.

| Criterion | State |
| --- | --- |
| Contract declared for every existing AI task | Proven by test, enforced at registration |
| Undeclared field or prohibited content refused | Proven by test |
| User permission alone does not satisfy the contract | Proven by test |
| DPO and Legal approval not claimed | Proven as a negative claim; approval stays under #121 |
