# Details: issue 2311 (2026-11-30)

Edit `missing_fields` in `src/core/src/zava_forward/core/ai_registry.py`: after the required-field loop, append `data_contract` if `entry.get("id")` has no `task_contracts.get`. Test patches `task_contracts.CONTRACTS` to drop `briefing` and asserts `is_registered("briefing")` is False and `Ai.text` returns an unregistered template result.
