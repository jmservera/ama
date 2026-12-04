# Plan: issue 2828 live baseline fix

1. [x] Add `LAW_REQUIRED_ROLE` and `law_timescale_request(bundle)` to `reference_grounding.py`.
2. [x] In `chat_panel.py`, append the request as the last element of the user turn for law questions when the reference bundle stays in the prompt; count it in the input budget.
3. [x] Add regression tests in `src/core/tests/test_awaabs_law_answer_2828.py` (model obeys only the user-turn request; request lists only stated timescales).
4. [x] Run targeted core and api tests, ruff, mypy; live local end-to-end proof with the live model.
5. [x] Research note under `docs/reference/research/` with the per-criterion table, index and log entries, original RPI records, commit.

Tier: FULL applies because src changes; rpi-checks.py --all is run by the coordinator only.
