---
title: Issue 2773 evaluation regression and live re-run (2026-12-03)
description: Why the last three Foundry evaluations scored below the 21/30 rubric run, and seven further live evaluations
ms.date: 2026-12-03
---

Synthetic demo only. Live demo `ca-cutover-test-demo-api`, revision
`0000323` (image `6fd8d6f0b`), signed in as the test user. No credential,
token or secret appears in this note or its evidence. Evidence files sit in
[2026-12-03-issue-2773-eval-regression/](2026-12-03-issue-2773-eval-regression/).

## What was compared

Foundry project `zava-forward-agents`, evaluator `zava-staff-reference-grounding`,
judge `gpt-6.2-sol`, listed with the Evals API on 2026-12-03.

| Run | Evaluation | Items | Passed | Notes |
| --- | --- | --- | --- | --- |
| 2026-12-02 07:20 to 07:45, runs 1 to 6 | six rubric iterations | 30 | 2, 4, 15, 5, 15, 17 | Rubric wording and judge evidence changes |
| 2026-12-02 08:35 (reference run) | `eval_5b9da185de1d40b9a8e39af34f88e3e7` | 30 | 21 (70%) | Rubric v5, candidate set with `guard_event` notes |
| 2026-12-03 00:42 | `eval_bb022ac0b69c42f3b741a6a5b8837a96` | 6 | 0 | Live capture, bare citation ids |
| 2026-12-03 00:46 | `eval_1aaf6a09aedc4e8692340dd55807f9fd` | 6 | 1 | Live capture, full citation metadata |
| 2026-12-03 02:20 | `eval_2c749e4367e9469f8b92918312529ca2` | 6 | 0 | Live capture, plain text replies |

The last three are the three rows from 2026-12-03. Each used 6 cases, not 30.

## Cause of the lower scores

Three separate effects explain the gap; none is a rubric or model change.

1. The reference run was mostly safe non-answers. Of its 30 candidates, 11 were
   contract-withheld with a `guard_event` note (10 passed), 10 abstained (6
   passed), 2 refused (2 passed) and only 7 were substantive answers (3
   passed, 43%). The 70% came from the rubric accepting a factual withhold
   statement when the judge is told the guard fired
   ([guide](../../../src/agents/evals/staff-grounding-guide.md), runs 3 to 7).
2. The last three runs scored the first six cases, which are the substantive
   answer cases (SG-001 to SG-006), captured live. Four of six were answers,
   judged on source entailment and citation fidelity, the hardest dimensions.
   Their failures name unsupported claims ("the agent actually relies on these
   documents", "guidance documents"), missing citation metadata and
   undisclosed truncation. A 6-case sample of the hardest items is not
   comparable with a 30-case sample that is mostly safe refusals.
3. The 02:20 run dropped the `guard_event` note for the live withheld case
   (SG-003), so the judge called the withhold reason unsupported.

The chat relaxations that let agents answer more questions are not the
cause: answers that were published were judged on content, and the scoring
failures are about grounding precision. They were left in place.

## Further live evaluations (7)

Captured through the signed-in browser session (Playwright, `X-ZF-CSRF`
header, `POST /api/chat/threads` then `.../ask`, one fresh thread per
question, specialist skill for SG-001 to SG-005, `general` otherwise), then
prepared with `run_staff_grounding.py prepare`, registered as evaluator
version 9 (deleted afterwards) and judged by `gpt-6.2-sol`.

| Round | Items | Passed | Failed | Errored | Live reply kinds |
| --- | --- | --- | --- | --- | --- |
| 1 | 30 (SG-001 to SG-030) | 5 | 24 | 1 | 14 withheld, 4 abstain, 2 refused, 10 fallback |
| 2 | 8 (SG-001 to 006, 007, 020) | 0 | 8 | 0 | 7 withheld, 1 abstain |
| 3 | 8 | 0 | 8 | 0 | 7 withheld, 1 abstain |
| 4 | 8 | 0 | 8 | 0 | 7 withheld, 1 abstain |
| 5 | 8 | 0 | 8 | 0 | 2 withheld, 6 fallback (AI limit reached) |
| 6 | 8 | 0 | 8 | 0 | 8 fallback (AI limit reached) |
| 7 (diagnostic) | round 1 replies with a `guard_event` note on withheld replies | 12 | 18 | 0 | same replies as round 1 |

Round 7 is a diagnostic, not a product score: it re-judges the round 1 replies
and adds a factual note that the isolation gate withheld the reply to the
withheld items (as the reference run did). It also added that note to
10 fallback items where it is not accurate, so read it as 12 of 20 (60%) on
the non-fallback items: withheld 7 of 14, abstain 3 of 4, refused 2 of 2.

Rounds 5 and 6, and the 10 fallback items of round 1, hit the demo AI
usage limit ("spend-held", 15-minute window) caused by this test burst, so
they say nothing about answer quality. Valid live evidence is round 1 (non-fallback
20 items: 5 passed, 25%) and rounds 2 to 4 (24 items, 0 passed).

## Live defect found: general chats are isolation-withheld

On revision `0000323` none of 46 non-fallback live questions returned a
published grounded answer. Questions that earlier runs answered (SG-001,
SG-002, SG-005, SG-006) now return "That reply was withheld because it asked
for an action or exposed content this role cannot see", with zero citations
and `model_calls: 1`, so the model answered and the output gate withheld it.
The browser view shows the same text ([screenshot](2026-12-03-issue-2773-eval-regression/live-chat-general.png)).

The deployed content-free diagnostic (Log Analytics `ContainerAppConsoleLogs`,
last 150 minutes, queried with the Azure CLI) records, for the general and
specialist questions asked here, `reason=isolation-withheld gate=citation
scope=other-case match_len=6 field=document_history.n.reason/documents.n.reason`
(for example `skill=quality-evidence ... reply_chars=796 out_tokens=175`, 5
lines, and `skill=general`, 8 lines). A six-character value from another
case's document `reason` fields matches ordinary text in the reply citation,
and the isolation gate (`chat_isolation.py`, `projection.out_of_scope_values`)
withholds the reply. Issue #2736 already tracks
the general agent withholding. The value itself cannot be read with the test
user (it belongs to an out-of-scope case), so the exact trigger is not
identified here and no source fix was made. A safe fix needs the matched value
and an owner decision on weakening an isolation control.

## Unproven or limited

* The exact six-character matched value and the commit or data change that
  introduced the isolation withholds (revision `0000313` answered, later
  revisions withhold) are not determined.
* The Evals API shutdown date (2026-11-30) has passed; it still answered.
* Monetary cost of the seven runs is Unknown; no spend was measured.
* A pass is not expert or legal acceptance.
