---
title: Issue 2736 verify4 changes
ms.date: 2026-12-03
---

Tier: FULL (src change); the coordinator runs the gate. `rpi-checks.py --all` was not run.

* `src/core/src/zava_forward/core/projection.py`: `withheld_value_fields` (key paths only).
* `src/core/src/zava_forward/core/chat_isolation.py`: `withheld_match` returns scope, length and field paths as short tokens.
* `src/core/src/zava_forward/core/chat_panel.py`: log `gate=%s scope=%s match_len=%s field=%s` so the redaction filter keeps each argument.
* `src/core/tests/test_reference_grounding.py`: log format test updated; new test runs the real redaction filter.
* `docs/reference/research/issue-2736-live-verify4-2026-12-03.md` and `2026-12-03-issue-2736-live-verify4/`: evidence.

Divergence: the first diagnostic edit was drafted before `implement-start`, then reverted and reapplied after it; the witness recorded a qualification that source was already dirty. No behaviour differs.

Validation: `src/core` `test_reference_grounding`, `test_chat_panel`, `test_chat_isolation_single_model_route`, `test_chat_privacy`, `test_chat_case_answers`, `test_regulatory_chat`, `test_ai_eval` (229) pass; `src/api` `test_ai_tasks`, `test_ai_consumption_api` (141) pass including `chat_evaluation`; ruff check passes; mypy shows only the 3 errors present before the change (missing OTLP stubs, unused ignore).

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000316 live from main a5925af46 | Proven | Revision list, image tag |
| Safety question withholds on a case that withheld before | Proven | 0122 and 0148 `isolation-withheld` |
| Gate log line read | Proven, value unreadable | `gate=<withheld>`, redaction filter |
| Colliding field identified | Unproven | Fixed diagnostic not deployed |
| Isolation not weakened; `chat_evaluation` passes | Proven locally | Tests above, no threshold change |
| Staff grounding vs 2 of 6 | Proven: 0 of 6 | Live rerun, evaluator and eval deleted |
| Fix live | Unproven | No push or deploy |
