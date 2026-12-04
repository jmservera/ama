---
title: Issue 2736 live verification of demo revision 0000314
description: Live chat, App Insights and staff grounding check of the demo (main 56b840beb), the chat defects found, the local fix and a per-criterion proven and unproven table
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Test user credentials were read at runtime and never printed. No Azure resource was created; the Foundry evaluator version registered for the grounding run was deleted afterwards.

## Live chat (case ZF-2025-0122, revision 0000314)

Playwright signed in through the demo login and asked three questions in the case chat. Screenshots: [general](./2026-12-03-issue-2736-live-verify2/chat-general.png), [safety](./2026-12-03-issue-2736-live-verify2/chat-safety.png), [multi-agent](./2026-12-03-issue-2736-live-verify2/chat-multi.png).

| Question | Result |
| --- | --- |
| General: "What can you help me with here?" | Withheld (0 sources, 4737 tokens) |
| Safety: "What is blocking this case?" | Withheld (0 sources, 4572 tokens) |
| Multi-agent: "Which funding and safety issues are open on this case, and who should act next?" | Routed to Funding evidence, answered, 8 sources (case record, decision rule, regulatory reference, workflow rules), 2846 tokens |

The API receipt (`consumption.withhold_reason`, CSRF header `X-ZF-CSRF: 1`) shows the reasons. Across cases ZF-2025-0148, 0331 and 0122 the `general` skill with a case withheld every time: "What can you help me with here?" gave `reference-contract` (5 of 5, always 600 completion tokens, the output cap, with 15.3k to 15.9k of 16000 context chars, so the one repair call cannot fit); "What is blocking this case?" gave `isolation-withheld` on 0148 and 0122 and `reference-contract` on 0331. The `general` skill without a case, and specialist skills with a case, answered. Console logs confirm the reasons (`chat-withheld skill=general reason=reference-contract` and `isolation-withheld`, 02:06Z and 02:15Z).

"Read saved document": none of the three answers grounded a saved reference document (the multi-agent regulatory source is a status item), so no button applied. The prior 2741 note proved the buttons on answers that did ground documents; this was not re-proven for a case answer here.

## App Insights (workspace log-cutover-test, since 01:55Z)

* `invoke_agent` spans for funding-evidence, employee-assistant, general, stock-prioritisation, works-resident-coordination, briefing, quality-evidence and assessment-preparation: 0 failed.
* Model answers carry `gen_ai.request.model=standard`, `gen_ai.response.model=gpt-4.1-nano-2025-04-14` and input and output token counts (for example 4137 and 600 for the general question).
* `chat` spans: 3 of 34 failed (result code 2) at 02:14Z, during the same window as local rate-limited replay attempts; their cause was not isolated. AppExceptions: 0.

## Staff grounding re-run

Baseline `staff_grounding_typed_reassessment_v1.json`: 2 of 6 (SG-001 and SG-003 pass). Live run on 0000314: six questions asked live (no case), judged by gpt-6.2-sol through a fresh evaluator version: **0 of 6** ([summary](./2026-12-03-issue-2736-live-verify2/staff-grounding-live-rerun-summary.json)). Live answers: SG-001, 002, 005 and 006 answered; SG-003 withheld `unsupported-status` (still regressed); SG-004 abstained. The judge reasons are mostly typed-citation metadata and added claims. My candidate citation metadata was trimmed, so 0 of 6 is a floor; the earlier 2741 run on 0000313 scored 1 of 6 with fuller metadata. No pass count improved.

## Defects and local fix

* A general-skill chat on a case withheld ordinary and safety questions with no fallback. `chat_panel.py` now runs the deterministic rules answer (built only from case facts the user may see) after `isolation-withheld`, and after `reference-contract` only when the model stopped at the output cap.
* SG-003: the partial-reference limitation exemption now covers negated wordings such as "not the complete PAS 2035 standard"; unnegated "the complete standard is held" is still withheld.

Tests: `test_case_chat_falls_back_to_rules_when_typed_reply_is_unusable` and `test_partial_reference_limitation_accepts_complete_standard_wordings` in `src/core/tests/test_reference_grounding.py`. They fail before the change. The fix is not deployed (no push, no production change), so live behaviour after it is unproven.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000314 live | Proven | Container app revision healthy, 100% traffic |
| General question not withheld | Not met live | Withheld on the case chat; answers without a case; fixed locally |
| Safety question not withheld | Not met live | `isolation-withheld`; fixed locally (rules answer), live after-state unproven |
| Multi-agent question answered | Proven | Funding agent answered with 8 sources |
| Read saved document on all grounded sources | Unproven in this run | No answer grounded a saved document; proven earlier on 0000313 by the 2741 note |
| invoke_agent spans carry model and tokens, no failed calls | Proven for `invoke_agent`; 3 `chat` span failures unexplained | App Insights queries above |
| Staff grounding vs 2/6 baseline | 0 of 6, below baseline | Summary JSON; SG-003 still withheld; fixed locally for the negated-wording case only |
| Exact raw model replies and cause of live `isolation-withheld` | Unproven | Replies are not retained; local replay did not reproduce the context |
