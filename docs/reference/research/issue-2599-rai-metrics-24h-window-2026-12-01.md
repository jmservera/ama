---
title: Issue 2599 rai-metrics 24 h window cleared on revision 0000281 (2026-12-01)
description: Live polling of GET /api/assistants/rai-metrics from blocked (over 10,000 persisted events) to counted, the rendered 24 h table on #/ai-observability and a final per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo, resource group `ama`, `ca-cutover-test-demo-api--0000281` (latest and latest ready revision at 09:10 UTC). Read-only: probes ran in Playwright (Chromium) as the Retrofit Programme Manager test user; credentials were read at runtime and never printed. Nothing was created or changed in Azure, no ledger row was pruned, `MAX_CHECKPOINT` (10,000, `monitoring_coverage.py`) and `rai_metrics.reconstruct` are unchanged, and no source file changed.

Evidence folder: [issue-2599-live-remeasure-0000281-2026-12-01/](./issue-2599-live-remeasure-0000281-2026-12-01/) (`probe_proposals.py`, `probe-result.json`, `poll_rai_metrics.py`, `rai-metrics-poll.jsonl`, `ui-assistants.png`, `ui-ai-observability.png`, `ui-ai-observability-final.png`).

## rai-metrics over time

The `persisted` count is the number of audit events inside the rolling 24 h window. It falls as the 2026-11-30 flood rows age out; the ledger itself is append-only and untouched.

| UTC | Status | Persisted |
| --- | --- | --- |
| 2026-12-01 08:10 (0000279 note) | blocked | 13,664 |
| 09:12 | blocked | 11,993 |
| 09:17 | blocked | 11,630 |
| 09:22 | blocked | 11,095 |
| 09:27 | blocked | 10,559 |
| 09:32 | blocked | 10,041 |
| 09:37 | counted | 9,547 |

At 09:37:17 UTC the endpoint returned HTTP 200, `status: counted` and non-null metrics: invocation 8,474, refusal 3, withheld 0, validation_failure 1, fallback 298, human_review 0, override 0, consumption 304, latency_samples 22, tokens 34,905. `#/ai-observability` then rendered the "AI activity, last 24 hours" table with those counts, the 360.501 s latency total, the Application Insights link and the back link (`ui-ai-observability-final.png`).

## Other live checks (same session)

* Six timed proposals calls (09:11:33 to 09:11:43 UTC): HTTP 200, 1.84 to 2.02 s, 50 tasks, 875,351 bytes each.
* Log Analytics, 100 min to 09:40 UTC: zero `worker failed`, `scan failed` or `sql-write-lock-busy` lines on any api revision (0000277 to 0000281). The only match is the agents `standby, queue consumption is off` line (0000013, 0000014).

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven | Code fix and tests in #2650 and #2656; live: zero failure lines for 100 min on 0000277 to 0000281 and the persisted count falling for 85 min with no new flood. The event-kind split of the original 18,444 rows stays unproven (SQL firewall) |
| rai-metrics returns clean 24 h metrics without weakening audit reconciliation | Proven for the demo, with a caveat | `counted` with non-null metrics at 09:37 UTC and the table rendered; the cause was ageing out of old rows, with no pruning, cap change or reconcile change. Caveat: the 24 h window now holds 8,474 invocation events, so a future surge over 10,000 in 24 h would block it again by design |
| Proposals endpoint under 10 s live | Proven | Six of six calls under 2.1 s on 0000281 as the Programme Manager user |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset; standby is the designed default in `worker.py`; enabling queue consumption is an owner decision |

Limits: one user, one session, synthetic data; the 8,474 invocation count is the demo's own volume and was not broken down by kind (SQL firewall blocks ledger queries from this machine).
