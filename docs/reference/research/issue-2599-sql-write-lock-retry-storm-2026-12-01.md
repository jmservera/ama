---
title: Issue 2599 SQL write-lock retry storm, evidence and fix (2026-12-01)
description: Read-only live evidence and code analysis for the assistant worker write-lock retry storm, with per-criterion proof status
ms.date: 2026-12-01
---

Synthetic demo, desktop only (owner decisions 2026-11-18). All live queries were
read-only against Log Analytics workspace `log-cutover-test` in resource group
`ama`; no Azure resource was created, changed or deleted. No credentials were
read or printed.

## Live evidence (read-only, 2026-12-01 00:2x UTC)

| Query (24 h window) | Result |
| --- | --- |
| Console lines containing `worker failed` | 555 rows, last 2026-11-30 19:40 UTC |
| Console lines containing `scan failed` | 115 rows, last 2026-11-30 22:49 UTC |
| Console lines containing `save waited` (chat answer save retries) | 61 rows |
| `http-slow GET /api/assistants/proposals` samples | 5.6 s, 5.9 s, 12.0 s, 8.9 s, 20.6 s on 2026-11-30 21:39 to 23:03 UTC (status 200) |
| `ca-cutover-test-demo-api` latest and latest ready revision | both `0000269`, no revision in flight |
| `ca-cutover-test-demo-agents` env `ZF_AGENT_RESULT_ROUTE` | not set, active revision `0000012` Running |

SQL access for a row-kind breakdown of `assistant_events` was attempted with the
existing Azure login and was refused by the server firewall (Deny Public Network
Access). Opening it would be an Azure change outside the goal, so the event-kind
split of the 18,444 rows is unproven.

## Code analysis

* Every write transaction takes the application-wide `zavaforward_write`
  applock (15 s timeout, `mssqlstore.BEGIN`); the store retries a busy lock up
  to `LOCK_RETRY_ATTEMPTS` (8) times, so one busy call can hold a caller for
  minutes. `listing()` (the proposals GET) uses `transaction()`, so it queues
  behind every writer.
* `_worker` slept a fixed `limits.backoff` (30 s) after any exception and a fixed
  1 s after a claim that made no progress (`execute` returned False). Both were
  constant: a held lock was retried forever at the same rate, and a refused claim
  re-took the write lock every second.
* `_scanner` retried at the fixed `scan_interval` (60 s), the "about every 60 s"
  cadence in the issue.
* A task whose claim is refused is set `disabled` (with a `disabled` event) and
  the proactive scan silently set it back to `pending` whenever `disabled()` for
  the capability was clear. The next claim refused it again and wrote another
  append-only event. Nothing bounded that loop per task.

Ranking of event sources (code reading only, not proven live): refusal and
requeue loop is the only unbounded writer of ledger rows; failed lock attempts
roll back and write nothing. The fix bounds both the lock pressure and the
ledger writes without removing any audit row.

## Fix

In `src/core/src/zava_forward/core/assistants.py` (sensor_consumer.py untouched):

* `_bounded_delay`: exponential back-off, first failure unchanged (30 s worker,
  60 s scan), doubling per consecutive failure, capped at 900 s; the no-progress
  claim wait ramps 1, 2, 4 s up to the 30 s back-off. A success resets it.
* `_requeue_budget`: a proactive scan requeues a refused task at most
  `REQUEUE_LIMIT` (3) times; a person's request still revives it.
* Audit reconciliation, `MAX_CHECKPOINT` and the append-only ledger are unchanged.

Regression tests are in `src/api/tests/test_assistants.py` (`ScanInvocationEvents`).

## Agents standby (answered)

`zava_forward.agents.worker serve` prints `standby, queue consumption is off`
when `ZF_AGENT_RESULT_ROUTE` is not `enabled` (`runtime.ROUTE_FLAG`). The live app
has no such variable, so standby is the designed default, not a fault. Enabling
it is an owner decision and a production-style change, not made here.

## Acceptance criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven in code and tests; live effect unproven | Analysis above; 3 new regression tests fail before and pass after (one errors on the missing constant before the fix); 375 related tests pass; live event breakdown blocked by SQL firewall |
| rai-metrics returns clean 24 h metrics without weakening audit reconciliation | Unproven live | Needs deploy of this fix, then up to 24 h for the 18,444 rows to leave the window; no pruning of the append-only ledger was done and `MAX_CHECKPOINT` is unchanged |
| Proposals endpoint under 10 s live | Unproven | Live samples 5.6 to 20.6 s before the fix; no deploy authorised in this task |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset live; `worker.py` standby branch |
