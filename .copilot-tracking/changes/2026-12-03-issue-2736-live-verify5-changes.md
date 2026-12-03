---
title: Issue 2736 verify5 changes
ms.date: 2026-12-03
---

Tier FULL (src change); the coordinator runs the gates. No `rpi-checks.py --all`.

## Changes

* `src/core/src/zava_forward/core/projection.py`: `_is_role_label` skips a closed role label (`Resident`, `Representative`, `Officer`) at a `raised_by` leaf in `withheld_case_values` and `out_of_scope_values`.
* `src/core/src/zava_forward/core/chat_case_answers.py`, `chat_panel.py`: `reference_standard_question` keeps a reference-standard question that only names PAS 2035 out of rules-first routing.
* `src/core/tests/test_reference_grounding.py`: two tests (role label, routing); the routing test fails without the change.
* Research note, evidence folder, index and log entries.

## Validation

* `test_reference_grounding` 35 tests pass; `test_ai_eval` (chat_evaluation) 14 pass; api `test_ai_tasks`, `test_ai_consumption_api`, `test_heldout_eval_api` 148 pass.
* Full `src/core` discover: 4602 run, failures only in `test_device_registry_azure`, `test_telemetry` and `test_discovery_assistant_demo`, caused by missing Azure/OpenTelemetry packages and an uninstalled `zava_forward` in this environment; none touch chat, projection or isolation.
* `ruff check` clean; `mypy` shows the same 3 errors as the base (telemetry imports, unused ignore).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000317 live from main bb6d6024f | Proven | Revision list, image tag |
| Safety question asked on 0122 and 0148 | Proven | Both `isolation-withheld` |
| gate, scope, match_len, field read from logs | Proven | `gate=citation scope=other-case match_len=7 field=nomination_records.n.corrections.n.raised_by` |
| Colliding field identified | Proven | `raised_by` (label `Officer`, 7 characters, from the closed vocabulary) |
| Fix without weakening isolation; chat_evaluation passes | Proven locally | Tests above |
| Staff grounding cause investigated | Proven for SG-003 routing; harness citation gap documented | Research note |
| Staff grounding 2 of 6 or better live | Unproven | Needs deploy and a judge run |
| Fix live on the demo | Unproven | No push by rule; the coordinator deploys |
