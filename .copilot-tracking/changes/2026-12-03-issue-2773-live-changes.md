---
title: Issue 2773 changes
ms.date: 2026-12-03
---

Tier: focused. Documentation and evidence only; no `src/` change, no gate run. Classification basis: no code, workflow, dependency or Dockerfile edit.

Changes

* Added [docs/reference/research/2026-12-03-issue-2773-eval-regression.md](../../docs/reference/research/2026-12-03-issue-2773-eval-regression.md) and its evidence folder (results JSON, live capture kinds, browser screenshot).
* Updated `docs/reference/README.md` and appended to `docs/reference/log.md`.
* Azure: registered evaluator version 9 and deleted it; created 7 Foundry evaluations (kept as evidence). No other estate change.
* Chat relaxations untouched.

Per-criterion table (the issue has no tickable list; criteria taken from the goal)

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find the last 3 evaluations and the 70% 30-case run | Proven | Foundry listing in the research note |
| Explain why the last 3 were worse | Proven for the evaluation design (30 mostly safe items with guard notes vs 6 hardest items, one without a guard note); live product contribution proven by logs | Research note, per-item judge reasons |
| Run 5 to 10 more evals against the live demo as the test user and report scores | Proven (7 runs: 5/30, 0/8 x3, 0/8 x2 rate-limited, diagnostic 12/30) | `results_all.json`, `results_r7.json`; rounds 5 and 6 invalid for quality (AI limit) |
| Do not revert the relaxations | Proven (no source change) | Git diff touches docs only |
| Do not break chat, telemetry or isolation behaviour | Proven (no source change) | Git diff |
| Exact trigger of the live isolation withholds (6-character value) | Unproven | Value belongs to an out-of-scope case; routed to #2736 |
| Fix for the live isolation withholds | Unproven, not attempted | Needs the matched value and an owner decision on an isolation control |
