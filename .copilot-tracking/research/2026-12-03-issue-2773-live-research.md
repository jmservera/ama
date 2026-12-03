---
title: Issue 2773 research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

Primary evidence note: [docs/reference/research/2026-12-03-issue-2773-eval-regression.md](../../docs/reference/research/2026-12-03-issue-2773-eval-regression.md).

Findings

* The issue lists no tickable acceptance criteria; the goal text defines six (see the changes record).
* Foundry listing: last three evaluations (2026-12-03 00:42, 00:46, 02:20) scored 0/6, 1/6, 0/6; the reference run (2026-12-02 08:35) scored 21/30.
* Cause: reference set was mostly safe non-answers with `guard_event` notes (7 of 30 substantive, 3 passed); the last three judged the six hardest substantive cases, one without the guard note.
* Seven new live evaluations: 5/30, 0/8 x5, and a diagnostic 12/30. Live revision 0000323 isolation-withholds every grounded question (citation gate, other-case, 6 characters, document reason fields); rounds 5 and 6 hit the demo AI limit.
* Throwaway evaluator version 9 deleted. No source change; the isolation defect is tracked by #2736 and needs the matched value and an owner decision.
