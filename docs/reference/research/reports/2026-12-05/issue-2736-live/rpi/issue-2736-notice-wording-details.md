# Details: issue 2736 notice wording (2026-12-05)

* Phase 1: `chat_panel.py` gains `NOTHING_RETRIEVED`, a `reference_retrieved` flag set where the reference bundle loads, and a final override before `finish(...)` for `kind == "withheld" and not (case_id or reference_retrieved or references_omitted)`.
* Phase 2: one sentence in `REFERENCE_REPLY_INSTRUCTIONS` before "Keep the combined answer".
* Phase 3: test A asserts a caseless withheld reply with an empty bundle returns `NOTHING_RETRIEVED` with the manual route and none of the invented reasons; test B asserts the instruction text.
* Phase 4: unittest on chat_panel, reference grounding, withheld over-fire, ai_eval, chat case answers and awaab's law tests; mypy baseline has 3 pre-existing errors in other files.
