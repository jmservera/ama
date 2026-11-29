---
title: Issue 146 critique, run 20261129T113123Z
ms.date: 2026-11-29
---

Executed once on the final candidate. Verdict: proceed, findings applied directly.

* Duplicate paging risk: a workspace-wide job failure rule would fire alongside per-job metric alerts. Applied: exclude jobs that have a per-job rule (`jobNames` plus the live receiver and simulator).
* Privacy: the rule and tile read only time, app or job name and reason; `Log` is tested with `has`, never projected. Applied.
* Honesty: a no-row result is not healthy; the tile and runbook say so, and the replica tile is a proxy, not availability-test evidence or an SLO. Applied.
* Gate: the new rule stays disabled unless `candidateAlertsEnabled`, matching sibling rules; live activation is a separate human decision (no deploy here, no drill).
* Test impact: signal-matrix, coverage and inventory tests enumerate alerts; they must list the new rule.
