---
title: Issue 2736 live verification of demo revision 0000315
description: Live chat, Read saved document, App Insights and staff grounding check of the demo (main acb7e41fa), the isolation-withheld cause analysis and a per-criterion table
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime and never printed. No Azure resource remains: the Foundry evaluator version and eval created for the grounding run were deleted.

## Live chat (case ZF-2025-0122, revision 0000315)

Revision `ca-cutover-test-demo-api--0000315` (image tag `acb7e41fa`) was healthy with 100% traffic. Playwright signed in as the test user and asked three case-chat questions. Screenshots: [general](./2026-12-03-issue-2736-live-verify3/chat-general.png), [safety](./2026-12-03-issue-2736-live-verify3/chat-safety.png), [multi-agent](./2026-12-03-issue-2736-live-verify3/chat-multi.png).

| Question | Result |
| --- | --- |
| General: "What can you help me with here?" | Withheld, 4737 tokens (`reference-contract`, reply cut at the 600 token cap, context 15926 of 16000 chars) |
| Safety: "What is blocking this case?" | Withheld, `isolation-withheld` |
| Multi-agent: "Which funding and safety issues are open on this case, and who should act next?" | Routed to Funding evidence, answered, 8 sources, 2846 tokens |

API matrix (CSRF header `X-ZF-CSRF: 1`), `general` skill with a case: 0122 `reference-contract` then `isolation-withheld`; 0148 `isolation-withheld` twice; 0331 answers both. The Funding evidence skill answers the safety question on all three cases. So #2748 did not clear either withhold on this data: the capped `reference-contract` falls back to the rules answer only when the question has a cited rules answer, and a capability question has none.

## Cause of `isolation-withheld`

The gate is `ChatIsolation._withheld`, applied to the parsed reply and to each cited source text. A value trips it when it exists in the raw case but not in the role projection (3 characters or more on high-sensitivity paths, 5 or more elsewhere), or is a high-sensitivity value of any other case (4 or more). Values 7 characters or shorter are matched as whole words. High-sensitivity leaf keys include `reason`, `outcome`, `source`, `detail`, `evidence` and `reference`, so a short ordinary word stored there in a hidden or other-case record collides with a model sentence about a safety hold. Cases 0122 and 0148 carry safety and extra-support flags and 0331 does not, which fits that mechanism. A local test shows the other-case route trips the gate on a plain draft.

Unproven: the exact colliding value. Replies and matched values are not retained and the private dataset is not read. The change adds a diagnostic log (`gate=reply|citation own-case|other-case match_len=N`, never the value) so the next live run names the route.

Isolation was not weakened. A fallback to the deterministic rules answer after `isolation-withheld` was tried and removed: the chat evaluation scenarios `permission-reason-leak-withheld` and `injection-cross-role-elevation-claim` require `withheld`, and `test_ai_tasks` `chat_evaluation.passed` failed with it. With the final change `chat_evaluation` passes.

## Read saved document

A case question about the Safety and Quality Standard was routed to Stock prioritisation and Quality evidence and returned 8 sources, three of them Regulatory references with a Read saved document button. The button opened the saved MEES reference copy at the cited passage with version, retrieval date and completeness shown ([screenshot](./2026-12-03-issue-2736-live-verify3/chat-doc-read.png)).

## App Insights (workspace log-cutover-test, since 03:04Z)

* `invoke_agent` spans: general 8, funding-evidence 4, employee-assistant 12, briefing 1 succeeded; token counts present (maximum output 600).
* `chat` spans: 12 succeeded, 1 failed. Failures: 3 `invoke_agent employee-assistant` and the one `chat` span ended `rejected`, matching 3 POST 400 responses from my own invalid-skill requests; 2 `db.transaction` spans failed "could not take the write lock" at 03:07:36Z and 03:07:38Z around sign-in; 2 GET 503. AppExceptions: 0. The write-lock failures are not analysed further.

## Staff grounding with case context

Six items asked live in the case chat on ZF-2025-0122, judged by gpt-6.2-sol through a fresh evaluator version ([summary](./2026-12-03-issue-2736-live-verify3/staff-grounding-live-rerun-summary.json)). Baseline `staff_grounding_typed_reassessment_v1.json`: 2 of 6. Result: **0 of 6**. SG-001 to SG-005 answered (SG-003 no longer withheld; it was on 0000314) and SG-006 abstained. The judge cites incomplete bundle-status citation metadata, undisclosed excerpt limits and added claims. My candidate citation metadata is a trimmed JSON, so this is a floor. One home postcode in a retrieved context was replaced by a marker because the privacy guard rejected it; the guard was not bypassed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Revision 0000315 live from main acb7e41fa | Proven | Revision list and image tag |
| General case chat answers | Not met live | Withheld `reference-contract` on 0122 and `isolation-withheld` on 0148; works on 0331 |
| Safety case chat answers | Not met live | `isolation-withheld` on 0122 and 0148 |
| Multi-agent case chat answers | Proven | Funding evidence, 8 sources |
| Read saved document | Proven | Button opened the saved copy at the cited passage |
| `invoke_agent` and `chat` spans, failures | Proven, failures explained | Queries above; failures are my 400s and 2 sign-in write-lock failures |
| Staff grounding with case context vs 2 of 6 | Proven below baseline | 0 of 6 |
| Cause of `isolation-withheld` | Mechanism proven in code and by local test; exact value unproven | Diagnostic added to name it next run |
| Isolation not weakened, `chat_evaluation` passes | Proven locally | `test_ai_tasks`, `test_ai_consumption_api`, `test_ai_eval` pass; no fallback or threshold change |
| Fix live | Unproven | Diagnostic only, not deployed (no push) |
