---
title: Issue 2599 proposals listing stage timing and batched reads (2026-12-01)
description: Per-stage spans and batched task, staff, case and history reads for the proposals GET, with local statement counts and a per-criterion proven/unproven table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo. Refs #2599. Follows [the consent-read note](./issue-2599-proposals-listing-consent-reads-2026-12-01.md). Nothing was deployed and no Azure resource was touched.

## Change

* `telemetry.stage` adds span-only timing with a closed vocabulary (`listing.authorize`, `listing.select`, `listing.history`, `listing.views`). It records no metric and no event field, so the live split of the 60 s is readable in Application Insights after a deploy.
* The listing query returns full task rows, so the per-task row read is gone.
* Events and totals for all listed tasks come from one windowed statement (50 latest per task, newest first, same order and cap as `detail`).
* Staff and case rows are read once per listing; the role, scope and revocation checks still run per capability.
* `sensor_consumer.py` is unchanged.

## Measurement (SQLite trace counter, 5 homes, 20 tasks)

| Statement | Before | After |
| --- | --- | --- |
| Whole listing | 225 | 123 |
| Task row by id | 20 | 0 |
| Events page and count | 40 | 1 |
| Staff by email | 29 | 1 |
| Case by id | 20 | 5 |

Wall time is not evidence locally (no network latency). SQL Server execution of the window query was not run here.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm fixed in code | Proven earlier (#2650, #2656), unchanged | Earlier notes |
| rai-metrics clean 24 h metrics | Unproven | Needs the over-limit rows to leave the 24 h window; no code change |
| Proposals under 10 s live | Unproven | Needs a deploy of this commit and a re-measure; the spans will show the remaining stage |
| Agents standby explained | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset; owner decision |
