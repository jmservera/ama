# Changes: issue 2736 notice wording (2026-12-05)

Process note: the source edits were first drafted before this record existed; they were stashed, the research, critique and plan phases were witnessed, and the identical edits were restored after `implement-start`.

## Source changes

* `src/core/src/zava_forward/core/chat_panel.py`: `NOTHING_RETRIEVED` notice, used when a reply is withheld with no case, no retrieved reference and no omitted references (manual route kept); one sentence in `REFERENCE_REPLY_INSTRUCTIONS` labelling consultation, proposal or draft documents as proposals and barring claims about informing sources beyond the supplied references.
* `src/core/tests/test_reference_grounding.py`: `test_withheld_with_nothing_retrieved_invents_no_reason`, `test_reference_instructions_label_proposals_and_limit_source_claims`.

## Validation

* `unittest` on `test_reference_grounding` (46 tests), plus `test_chat_panel`, `test_withheld_overfire_2736`, `test_ai_eval`, `test_chat_case_answers`, `test_awaabs_law_answer_2828` (135 tests): all pass.
* `ruff check`, `ruff format --check`: pass. `mypy`: 3 errors in 2 other files, identical without the change (pre-existing).
* Tier FULL by rule (src change); the complete local gate was not run here (coordinator runs gates). Hosted CI not observed (no push).

## Acceptance criteria

The issue states no ticked or unticked checklist; the goal brief gives two fixes.

| Criterion | Status | Evidence |
| --- | --- | --- |
| Nothing retrieved: withheld reply and notice say only that nothing was retrieved, no invented guard action or citation reason; manual route kept | Proven by unit test | `test_withheld_with_nothing_retrieved_invents_no_reason` |
| Consultation or proposal documents labelled as proposals; no claim of informing sources beyond supplied references | Proven only that the instruction is present (`test_reference_instructions_...`); model behaviour not proven | Judge re-run needed |
| Round 7 eval improves from 12/30 | Unproven | Live model evaluation and the round 7 harness were not re-run; model spend and judge run are outside this change |
| Existing behaviour and telemetry preserved | Proven for chat tests run | Withhold reason, receipt and log unchanged; 135 tests pass |
