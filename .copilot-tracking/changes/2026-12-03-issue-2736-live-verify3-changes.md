---
title: Issue 2736 verify3 changes
ms.date: 2026-12-03
---

Refs #2736. Tier FULL (src change); the coordinator runs the complete gate. I did not run `rpi-checks.py`.

## Changes

* `src/core/src/zava_forward/core/projection.py`: `first_withheld_value` (returns the match); `contains_withheld_value` delegates, behaviour unchanged.
* `src/core/src/zava_forward/core/chat_isolation.py`: `withheld_match` returns scope (own-case or other-case) and match length, never the value.
* `src/core/src/zava_forward/core/chat_panel.py`: the `chat-withheld` log line adds `gate=reply|citation <scope> match_len=N`.
* `src/core/tests/test_reference_grounding.py`: `test_hidden_value_in_a_draft_stays_withheld_and_the_log_names_only_the_gate`.
* Research note `docs/reference/research/issue-2736-live-verify3-2026-12-03.md`, evidence folder, index and log.

## Divergence

A rules fallback after `isolation-withheld` was implemented and removed: `chat_evaluation` failed (`permission-reason-leak-withheld`, `injection-cross-role-elevation-claim`, 2 `test_ai_tasks` tests). Isolation and thresholds are unchanged.

## Validation

* `test_reference_grounding`, `test_chat_panel`, `test_ai_eval`, `test_chat_isolation_single_model_route`, `test_regulatory_chat`, `test_chat_privacy`, `test_chat_case_answers` (228 tests) pass; `src/api` `test_ai_tasks` and `test_ai_consumption_api` (141) pass including `chat_evaluation`.
* ruff check passes; mypy reports 3 pre-existing errors in `telemetry.py` and `device_provision.py`.
* Hosted CI was not observed; nothing was pushed.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| Revision 0000315 (acb7e41fa) live | Proven |
| General case chat answers | Not met live (reference-contract on 0122, isolation-withheld on 0148) |
| Safety case chat answers | Not met live (isolation-withheld on 0122 and 0148) |
| Multi-agent case chat answers | Proven (8 sources) |
| Read saved document | Proven (opened saved MEES copy) |
| App Insights invoke_agent and chat spans, failures | Proven; failures are my 400s and 2 sign-in write-lock failures |
| Staff grounding with case context vs 2 of 6 | Proven below baseline: 0 of 6 |
| Cause of isolation-withheld | Mechanism proven; exact value unproven, diagnostic added |
| Isolation not weakened, chat_evaluation passes | Proven locally |
| Fix live | Unproven (not deployed) |
