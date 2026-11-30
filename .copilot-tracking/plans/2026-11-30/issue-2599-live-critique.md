---
title: Critique of the issue 2599 plan (single pass)
ms.date: 2026-11-30
---

* Verdict: proceed. Executed once.
* Finding 1: audit completeness. A task first created reactively must still get its proactive invocation once; the check is per mode, not per task. Applied.
* Finding 2: do not touch `MAX_CHECKPOINT` or reconcile logic; the 24 h table recovers when the window drains. Applied; stated as unproven live until redeploy plus 24 h.
* Finding 3: a lock-free poll could see a task the claim then refuses; `claim` re-reads under the lock, so no correctness change. Accepted.
* No conflicts with confirmed decisions.
