# Plan: issue 2736 live (2026-12-06)

1. Add a `safety` intent pattern for "questions ... safety" with up to 60 non-sentence characters between (live gap: "what questions about gas or electrical safety should I raise" withheld on ZF-2026-0741).
2. Add a regression test in `src/core/tests/test_chat_case_answers.py` (intent and answer).
3. Run core chat tests, mypy, ruff; then deploy-free live proof is not possible (no deploy authorised); record unproven.
4. Record per-criterion table.
