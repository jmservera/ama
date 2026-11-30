# Plan: issue 2311 fail-closed contract registration (2026-11-30)

* [ ] Phase 1: `ai_registry.missing_fields` reports `data_contract` when `task_contracts.get(entry id)` is None, so `is_registered` is false and no dispatch happens.
* [ ] Phase 2: test in `tests/test_task_contracts.py` that an uncontracted task is refused (not registered, no model call).
* [ ] Phase 3: run `test_task_contracts`, core ai tests, mypy, ruff; write changes record with criterion table; review.

Tier: FULL classification (src change); `rpi-checks.py --all` is left to the coordinator.
