# Issue 2896 plan (2026-12-05)

Tier: FULL (src change); the coordinator runs gates, this worker runs targeted tests and mypy/ruff only.

1. Reword REFUSAL (chat_isolation) and WITHHELD, ISOLATION_WITHHELD, ACTION_WITHHELD, UNGROUNDED, REFERENCE_CONTRACT_WITHHELD, NOTHING_RETRIEVED, ABSTAIN in chat_panel: generic reason, human and manual route.
2. reference_grounding.INSTRUCTIONS: proposed/future wording, typed reference/<id> citations, state gaps.
3. chat_panel: append listed reference gaps to answers; keep reference/status cited.
4. Update tests; run core tests, mypy, ruff.

Critique (one pass, 2026-12-05): risk that tests pin old strings (apply: update them); risk that specific-cause receipts are lost (rejected: receipts unchanged, only user text is generic); the gap text must be fixed content, not model output (apply: append in code). Verdict: proceed.
