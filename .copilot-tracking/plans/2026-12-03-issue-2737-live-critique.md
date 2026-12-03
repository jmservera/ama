---
title: Issue 2737 critique - latency budget and empty-answer naming
description: Single critique of the final candidate plan
ms.date: 2026-12-03
---

Executed once. Verdict: proceed, three findings applied directly.

* Finding 1 (applied): measure the budget from the start of the question, not from the first model call, because 13 s to 14 s of SQL work precede the first call in the slow traces. Applied in the plan.
* Finding 2 (applied): the first sub-agent call always runs, so a slow question still gets one named agent rather than nothing. Applied in `_consult` (`replies` non-empty check).
* Finding 3 (applied): skipped agents are recorded in `sub_agent_failures` so they are named in the reply and in the receipt, and gates (isolation, unsupported_claims, action claim, guard) run unchanged on whatever replies exist.
* Rejected: lowering the six-call cap or editing `ai_prompts.py` (owner constraint). No conflict with a confirmed decision needing user input.
