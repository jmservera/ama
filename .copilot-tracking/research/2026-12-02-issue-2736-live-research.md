# Research: issue 2736, general agent withholds safety questions on a held case (2026-12-02)

Research disposition: executed. Planning Readiness: Ready.

## Question

On a case with a safety hold, "What is wrong in this case?" answers but "What are the non-compliant safety rules?" is withheld ("permitted sources do not cover the question"). Are reply checks too restrictive, or does the agent lack case information?

## Findings

1. The text is the `abstain` kind (`chat_panel.py` ABSTAIN), not a `withheld` guard. The abstain is the default (`kind = "abstain"`, around line 1484) and survives only when the model reply cannot be parsed into a cited answer and the deterministic fallback `_rules_answer` returns nothing.
2. `_rules_answer` runs `chat_case_answers.answer`, which keys on `INTENTS`. "What are the non-compliant safety rules?" matches no intent (no blocked, owner, status, unblock or pas2035 word), so the grounded answer is a `fallback` with suggestions and `_rules_answer` returns None.
3. The case information is not missing. `case_facts` already holds `hazards.N.*`, `work.blockers.*` and `gate.*`, and the fixed rule `workflow/safety-sequence` exists in `RULES`. For a specialist skill, `skill_sources` filters hazards out unless the intent adds them through `RULES_SOURCE_ROOTS`.
4. Local reproduction (case ZF-4, synthetic dataset, `/tmp/repro2736.py`, loopback only): with no model the reply is `fallback` ("I could not match that to a fact"); with a model returning an unusable reply it is `abstain`. "What is wrong in this case?" also matches no intent locally ("wrong" is not a blocked word), so it only answered live because the model produced a grounded reply. The model path for the second question fails live when the model's reply is not a valid cited answer (not observable without the sign-in credentials and a deployed fix).
5. The reply checks themselves (isolation, action-claim, regulatory guard, unsupported-claim tokens) are working as designed; loosening them would weaken the privacy and grounding gates. The gap is the deterministic rules fallback, which has no safety-rules intent.
6. Telemetry: `finish()` and the `invoke_agent` spans are independent of the answer kind; the existing tests `test_general_chat_has_its_own_agent_span_with_model_and_tokens` and related cover model and tokens.
7. Live: `ca-cutover-test-demo-api` runs image `zava-forward-api:64b022a7f` (built before this branch). Deploying is not authorised here (local commit only); sign-in credentials were not read. A live reproduction and live proof of the fix are therefore unproven.

## Decision

Add a `safety` intent to the deterministic case answers (cited hazards, the safety-sequence rule and recorded blockers; states that a person decides compliance), make it rules-first like the other rule intents, include hazards in its skill scope, and add "wrong" and "issues" to the blocked intent. No reply check, role gate or privacy gate changes.

## Acceptance criteria

The issue body states none beyond "research, reproduce, fix, test; do not break existing behaviour or telemetry". Treated as: reproduce (local), fix, regression tests, telemetry intact.
