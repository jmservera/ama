---
title: Issue 2828 live check, revision 338 (2026-12-04)
description: Why every Awaab's Law answer on revision 338 fell back to decision_rule, the fix, the meter alert cause and a per-criterion table
ms.date: 2026-12-04
---

Refs #2828. Synthetic demo, desktop only, owner decisions of 2026-11-18. Live read: `ca-cutover-test-demo-api` revision 338 (commit 74134f8d8), evidence file `/tmp/baseline-live-338-evidence.txt` (not committed; conversations CT-8e9571ab591f4da3, CT-e0972db3d7144931, CT-d61dc881547748c6, CT-3949e2beaabf440d, CT-f5bc417f7d354ae3, CT-19a7010efc1147bf).

## Why every answer became decision_rule

* Since 9e8889bef7 a draft that leaves out a timescale the stored provisions state is replaced by the stored-provision answer, and that answer has origin decision_rule. The replacement works as designed; the model draft is what fails.
* The deployed model (`standard`, gpt-4.1-nano-2025-04-14) ignored the new system-prompt sentence naming 24 hours, 10 working days and 5 working days. Replaying the exact production prompt against the live deployment gave 10 and 5 working days without 24 hours in 6 of 6 calls. App Insights on the live conversations also shows `zf.failure.reason unsupported-status` on some agent spans, which is the source check withholding a draft with a status word; both routes end in the stored-provision answer. Draft text is not kept in telemetry.
* Moving the same request into the last lines of the user turn (one `*` bullet per timescale with its hazard type) gave all three timescales in 3 of 3 direct calls. Through the full `ChatPanel` with the live model and the real law store: before the change 0 of 3 generative answers; after, 6 of 6 (case page 3, home page 3), one model call each, source check unchanged.

## Fix

* `reference_grounding.law_timescale_request` builds the request from the timescales the supplied provisions state; `chat_panel` appends it after the citation hint and counts it in the input budget. The system-prompt hint stays.
* `unsupported_claims`, `STATUS_CLAIM`, thresholds, the meter and `law_answer` are unchanged. The stored-provision replacement still guarantees all three timescales when a draft omits one.
* Regression test `test_user_turn_request_keeps_a_generative_answer_with_all_timescales` uses a model that states 24 hours only when the user turn asks for it; plus a unit test for the request wording.
* Not deployed: the owner brief allows no production change, so the live baseline stays failing until a deployment.

## Meter alert rows (46 in 3 hours)

The meter endpoint does not expose alert reasons, so the cause comes from App Insights agent spans between 10:58 and 13:58 UTC (`zf.failure.reason`):

| Reason | Count | When | Reading |
| --- | --- | --- | --- |
| spend-held (employee-assistant 20, general 13) | 33 | 11:51 to 11:59 | chat burst after a provider disturbance (11:47 to 11:51: provider-unavailable, model-unavailable, timeouts, gap-check rate-limited); the 15-minute call window held each chat |
| financial-held (assessment-preparation 7, funding-evidence 6) | 13 | 11:50, 12:40, 13:32 to 13:37 | background tasks held after timeouts and revision restarts; an unmatched reservation older than 40 s holds later attempts |

33 + 13 = 46, equal to the check. The rows age out of the 3-hour window; no code change. Raising limits is an owner decision.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Exact question asked 3 times from the case page, generative answer | Unproven live; proven locally | Revision 338 fails 3 of 3; local full panel with the live model 3 of 3 generative after the fix |
| Exact question asked 3 times from the home page | Unproven live; proven locally | Revision 338 fails 3 of 3; local 3 of 3 after the fix |
| 1 model call | Proven locally | Each local run shows model_calls 1; live revision 338 shows 1 call per chat |
| Source check pass | Proven locally | Draft passes the unchanged check; the check also tolerated the live model runs |
| 10 working days, 5 working days and 24 hours stated and cited | Proven locally, unproven live | Local runs and regression test; live needs a deployment |
| Conversation id on each answer | Proven | All six live runs carry CT- ids |
| Meter-held fallback states the timescales | Proven locally | `test_held_meter_answers_from_provisions_not_case_card_text` |
| Alert rows at most 10 | Cause identified, not cleared | See the table above; clears as the window ages |
| Chat latency, duplicate 'Resident decision' line | Not examined | Outside this live check |

## Validation

* `unittest` core `test_awaabs_law_answer_2828`, `test_chat_panel`, `test_reference_grounding` (139 tests) and api `test_chat_panel`, `test_gap_check` (105 tests): pass. `ruff check` and `ruff format --check` clean. `mypy` shows the 3 errors that exist without this change (missing OpenTelemetry stubs, one unused ignore).
* Tier: FULL applies because `src` changed; the coordinator runs the complete gate. `rpi-checks.py --all` was not run here. No deployment, no Azure change; model calls were direct read-only chat calls within the demo cap.
