---
title: Issue 2736 live verification 2 research
ms.date: 2026-12-03
---

Goal: verify demo revision 0000314 (main 56b840beb) live: three chat questions, Read saved document sources, App Insights invoke_agent spans, and a live staff-grounding re-run against the 2/6 baseline.

Research disposition: executed. Planning Readiness: Ready.

## Findings

* Live chat on case ZF-2025-0122 (test user, Playwright): general question "What can you help me with here?" withheld (0 sources); safety question "What is blocking this case?" withheld (0 sources); multi-agent question answered by the Funding evidence agent with 8 sources, none a saved reference document, so no "Read saved document" button applied.
* A live API matrix (CSRF header required) shows the withholds are deterministic for the `general` skill with a case: reason `reference-contract` (reply cut at the 600 token output cap, context 15.3k to 15.9k of 16000 chars so the repair call cannot fit) and `isolation-withheld`. Specialist skills with a case and the no-case general chat answer.
* Code cause (`chat_panel.py`): the rules fallback runs only for `abstain` and unsupported-claim withholds. `reference-contract` and `isolation-withheld` never fall back to the deterministic case answer, although `_rules_answer` only reads facts the user may see.
* SG-003 live: withheld `unsupported-status` on `assessment-preparation` (148 completion tokens) on revision 0000314, so the earlier fix does not cover every wording of the partial-standard limitation; the live word is not retained. The existing exemption only covers three fixed phrasings of "complete" next to "standard".
* App Insights since 01:55Z: `invoke_agent` spans for funding-evidence, employee-assistant, general, stock-prioritisation, works-resident-coordination, briefing, quality-evidence, assessment-preparation, none failed; model `standard`/`gpt-4.1-nano-2025-04-14` with input and output tokens present on model answers. 3 of 34 `chat` spans failed (result code 2) at 02:14Z, during the rate-limited local replay window; zero AppExceptions.
* Staff grounding live re-run (6 items, judge gpt-6.2-sol, evaluator version 9, deleted afterwards): 0 of 6 passed against the 2/6 baseline. Live answers: SG-001, 002, 005, 006 answered; SG-003 withheld; SG-004 abstained. Judge reasons cite missing typed-citation metadata and unsupported additions; my candidate citation metadata was a trimmed JSON, so the 0/6 is a floor (the 2741 run scored 1/6 with fuller metadata).

Evidence files: `docs/reference/research/2026-12-03-issue-2736-live-verify2/`.
