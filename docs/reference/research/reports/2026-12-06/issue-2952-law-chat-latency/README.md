---
title: Awaab's Law chat latency and repeat-ask 400 (issue 2952, demo)
description: Profile of the 18-46 s law-chat answers and the "Output attribution is immutable" 400, with the fix and a per-criterion evidence table
ms.date: 2026-12-06
---

Synthetic demo data only. Issue 2952 does not exist on GitHub (`gh issue view` fails), so the criteria are derived from the task goal. Source: demo verification report FAIL-2. Original RPI records are in [rpi/](./rpi/).

## Findings

* App Insights (workspace `log-cutover-test`, app `appi-cutover-test`, resource group `ama`): the model `chat` span is 3-5.4 s every run. The delay is untraced time before the model (0.03-33.7 s) and after it (1.2-66.8 s).
* The failed ask (93.9 s) finished its model call in 4 s, then spent 66.8 s untraced before the 400. This matches answer-save lock timeouts of 15 s with retries.
* At 21:08:00-41 the API queued more than 25 single-row GETs of 5-43 s and 15 `db.transaction` spans that failed at exactly 15.0 s. The store uses one shared connection per process and `BEGIN IMMEDIATE`, so transactions serialise.
* A local benchmark at 32,000 ledger rows shows each ledger operation costs about 0.1 s, so the ledger scan alone does not explain 18-46 s.
* The 400 is `ValueError("Output attribution is immutable.")` from `Consumption.output`. It escaped `publish_output` and failed the answer save. The exact live trigger is not provable (no exception row).

## Fix

* `AttributionConflict(ValueError)` is raised for the immutable case; `publish_output` returns a `conflict` status and the chat keeps the delivered answer.
* The chat output id is now `chat:{thread}:{meter_root}`, unique per ask, so a repeat ask cannot collide with an earlier row.
* Deferred: a lock-free `dispatch_check` (rejected in critique: MSSQL READ COMMITTED blocking and `_cache_lock` inversion, unverifiable here) and lock-wait instrumentation.

## Criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Profile latency | Proven | Findings above |
| C2 Fix latency cause | Unproven | Cause is lock queuing; the safe fix could not be validated on MSSQL |
| C3 Under 10 s live | Unproven | No deployment authorised; no live rerun |
| C4 Profile the 400 | Proven (mechanism) | Code trace; live trigger not provable |
| C5 Fix the 400 | Proven by tests | `test_publish_output_reports_conflict_instead_of_raising`, `test_attribution_conflict_keeps_delivered_answer`, updated id assertions |
| C6 Regression test and commit | Proven | Core 138 and api 129 targeted tests pass; local commit, not pushed |
