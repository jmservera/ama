# Details: issue 2736 live

Phase 1: edit `INTENTS` `safety` in `src/core/src/zava_forward/core/chat_case_answers.py`. Ordering is unchanged, so funding, claim, unblock and visit intents still win first. Privacy and role gates are untouched.
Phase 2: add test phrases to `test_safety_rule_questions_get_a_cited_rules_answer`.
