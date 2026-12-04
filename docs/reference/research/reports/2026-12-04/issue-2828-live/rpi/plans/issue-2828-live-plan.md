# Plan: issue 2828 live fix (2026-12-04)

1. chat_panel/reference_grounding: name the stated timescales in the law prompt; replace a passing draft that misses any stated required timescale with the stored-provision answer.
2. law_answer: choose sentences so each required timescale is covered before filling the budget.
3. gap_check: reword item questions for a multi-document request; thresholds unchanged.
4. Tests in src/core/tests/test_awaabs_law_answer_2828.py and gap check tests; ruff, mypy in src/core.
5. Research note under docs/reference/research with per-criterion table; knowledge-base index and log; preserve RPI records under docs/reference/research/reports/2026-12-04/issue-2828-live/rpi/.
6. Tier: FULL (src change) classified, but rpi-checks.py --all is not run here (coordinator runs gates); focused local tests only.
