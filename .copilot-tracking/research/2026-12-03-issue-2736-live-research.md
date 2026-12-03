---
title: Issue 2736 live research
ms.date: 2026-12-03
---

Task: #2736 "General agent withholds safety questions on a case with safety hold"; goal from the 2741 live verification (revision 0000313): general case-chat questions withheld or abstained, staff grounding SG-003 regressed (1/6 against 2/6). Research disposition: executed. Planning Readiness: Ready.

## Evidence

* Live App Insights console log (workspace in /tmp/w, window 2026-12-02 22:39 to 2026-12-03 00:41 UTC) records `chat-withheld skill=general reason=...` with reasons `unsupported-status`, `reference-contract`, `isolation-withheld`, and for other skills `unsupported-number`, `action-claim`, `tool-like-output`. No `scope-changed` line was logged live in that window.
* Local replay (throwaway scripts outside the repo, real Azure OpenAI `standard` deployment gpt-4.1-nano with the exact production system prompt and prompt builder, real regulatory corpus seeded from `docs/reference/regulatory`, synthetic case ZF-1):
  * Case-chat general questions ("What can you help me with here?", "Explain what you can do in general terms.", "...in this workspace?") were answered 9 of 9.
  * SG-003 ("Is the BSI overview the full PAS 2035 standard?"), no case: withheld 3 of 3 (`unsupported-number-and-status`, `unsupported-number` twice). The model cited only `reference/status` and wrote "PAS 2035" and "complete details" in the answer and handoff.
* Deterministic reproduction of a second defect: with a stub model and a valid typed reply, a general question whose reference search matches nothing ("Hello", "Thanks", or any question in a reference store that does not match) is withheld with `scope-changed`, with and without a case. The same stub answers when the question matches reference text.

## Root causes (code)

1. `src/core/src/zava_forward/core/chat_panel.py` `_ask`: when the question retrieves no reference provision, the general agent re-queries the topic with an empty question (#2730 behaviour) and uses that bundle. After the model call the freshness check re-queries with the original question, gets an empty bundle, and treats the difference as a changed scope (`current_bundle != reference_bundle`, then `current_sources != sources`). Every such answer, including a model answer or a model-unavailable fallback, is replaced by the withheld text.
2. `unsupported_claims`: a name such as "PAS 2035" that the user typed and the answer echoes carries the number 2035 that no supplied source states (the BSI overview is not among the retrieved provisions), and the adjective "complete" in "complete details" or "complete standard text" counts as a status claim. SG-003's honest answer ("the overview is not the full standard") is withheld as ungrounded.

## Not proven for the demo

* The live reasons `isolation-withheld`, `reference-contract` and live `unsupported-status` for general questions inside case ZF-2025-0122 could not be reproduced: the live case data is in the demo SQL store and the withheld model text is not retained (logs hold codes only). A local general question on a synthetic case was answered every time.

## Selected approach

Fix 1 and 2 in `chat_panel.py` with regression tests in `src/core/tests/test_chat_panel.py` and `test_reference_grounding.py`; keep grounding, "Read saved document" sources and telemetry unchanged.
