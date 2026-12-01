---
title: Issue 2599 r9 research
ms.date: 2026-12-01
---

Disposition: executed. Planning Readiness: Ready.

Question: can the last unticked criterion (rai-metrics returns clean 24 h metrics without weakening audit reconciliation) be proven now on `ca-cutover-test-demo-api--0000281`?

Evidence (read-only, synthetic demo):

* Latest and latest ready revision both `0000281` at 09:10 UTC.
* `rai-metrics` persisted count fell 13,664 (08:10) to 11,993 (09:12) to 11,630 (09:17), still `blocked` over `MAX_CHECKPOINT` 10,000 (`monitoring_coverage.py:681`, `rai_metrics.reconstruct`). The count falls because old rows leave the 24 h window; no pruning is allowed.
* Log Analytics, last 75 min: no `worker failed`, `scan failed` or `sql-write-lock-busy` on api revisions 0000277 to 0000281; only the agents standby line (0000013, 0000014).
* Proposals: six of six calls 1.84 to 2.02 s, 200, 50 tasks.
* Code read: `reconstruct` blocks only when `len(ids) > MAX_CHECKPOINT`; no defect, so no src change. Reconciliation is untouched.

Method: poll the endpoint every 5 minutes (100 min cap) and record the first non-blocked reading. Evidence folder: `docs/reference/research/issue-2599-live-remeasure-0000281-2026-12-01/`.
