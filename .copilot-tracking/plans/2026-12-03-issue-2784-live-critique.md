---
title: Issue 2784 plan critique
ms.date: 2026-12-03
---

Critique executed once on the final candidate plan. Verdict: proceed with changes applied directly.

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | A check that cannot read its source must not turn into PASS; unreadable data must be BLOCKED, not FAIL, so the owner sees the difference | Applied: BLOCKED for missing read path, FAIL only for a read value that differs |
| 2 | Sign-in values and cookies must never reach output or disk in the repository | Applied: read at runtime, session in memory, only case ids and counts printed |
| 3 | Writes: any non-GET request must be refused in code | Applied: a GET-only wrapper that raises on other methods, tested |
| 4 | Missing spec 2781 invites silent invention | Applied: every assumed expected value is a named constant with an `ASSUMED` note and overridable by flag |
| 5 | Model call must be opt-in | Applied: `--with-model-call` only; default NOT RUN |
| 6 | Tier: no `src` change, so the focused tier applies; add tests for the pure evaluators | Applied |

No finding conflicts with a confirmed owner decision.
