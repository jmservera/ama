---
title: Issue 2599 r9 changes
ms.date: 2026-12-01
---

Docs and evidence only; no src change. Tier: focused (no src, workflow, dependency, deployment or Azure change). Local checks: link and diff review; hosted CI not observed (nothing pushed).

Files: `docs/reference/research/issue-2599-rai-metrics-24h-window-2026-12-01.md` (new), evidence folder `docs/reference/research/issue-2599-live-remeasure-0000281-2026-12-01/` (new), `docs/reference/README.md` (index row), `docs/reference/log.md` (entry). No Azure resource created or changed.

| Criterion | Status | Evidence |
| --- | --- | --- |
| Retry storm fixed in code, no flood | Proven (original 18,444-row kind split unproven, SQL firewall) | zero failure log lines 100 min on 0000277 to 0000281 |
| rai-metrics clean 24 h metrics, reconciliation intact | Proven for the demo | counted at 09:37 UTC, 9,547 persisted, table rendered; no prune or cap change; a future over-10,000 surge would block by design |
| Proposals under 10 s live | Proven | 1.84 to 2.02 s, 6 of 6 |
| Agents standby explained | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset, designed default |
