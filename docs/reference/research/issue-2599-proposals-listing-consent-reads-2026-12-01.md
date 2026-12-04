---
title: Issue 2599 proposals listing, per-task sensor consent reads (2026-12-01)
description: Local query-counter measurement and fix for the 54-60 s proposals GET that remained on revision 0000272 after the write lock was removed, with a per-criterion proven/unproven table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo. Refs #2599. Follows the 0000272 re-measure (54.4 to 59.8 s, 866,260 bytes, no long `db.transaction` span; kept in the 031301Z worktree note `issue-2599-recheck-revision-0000272-2026-12-01.md`, not retaken here). Nothing was deployed and no Azure resource was touched in this task.

## Slow path found

`Assistants.listing` reads up to 50 tasks. For every quality-evidence task, `_view` called `sensor_consumer`-backed consent through `sensor_view.consent`, which ran a fixed set of index and count reads and then one `SELECT body FROM sensor_consumer_control WHERE sensor_id=?` per control (up to `CONTROL_MAX` = 100 per home). `capture_source` repeated the same read once per case. Each statement is a network round trip to Azure SQL, so the cost is thousands of sequential statements and no single long transaction span. This matches the live symptom; the live share of the 54 to 60 s is inferred, not profiled.

## Measurement (SQLite, `set_trace_callback` counter on `_listing`, read connection, 5 cases)

| Case | Before | After |
| --- | --- | --- |
| 20 tasks, no sensor controls | 155 statements | 155 (unchanged) |
| 20 tasks, 40 controls per home | 615 statements | 225 statements |
| Control-body reads, 30 controls per home (regression test) | 300 | 10 or fewer (2 per home) |

Wall time locally is about 0.1 s both ways because SQLite has no network latency, so statement count is the evidence.

## Fix

* `sensor_view._controls` fetches control bodies in keyed `IN (...)` chunks of 500 instead of one statement per sensor; the consent and completeness rules are unchanged, so declined or unknown consent still withholds.
* `Assistants._view` reads consent once per home and sensor set per listing through its existing memo. Other callers (dispatch, send) are unchanged.
* `sensor_consumer.py`, the 50-row page, the cursor and the response shape are unchanged.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven for the lock holder and storm, as before | Merged #2650 and #2656; live 0000272 showed no contention failures and no minute-long span (0000272 note). Event-kind breakdown of the earlier 18,444 rows stays unproven (SQL firewall) |
| rai-metrics returns clean 24 h metrics without weakening audit reconciliation | Unproven | Last live reading `blocked`, `persisted: 16307`, over `MAX_CHECKPOINT` 10,000; no code change here, reconciliation untouched; clearing waits on the 24 h window (expected about 2026-12-02 01:30 UTC, arithmetic only) |
| Proposals endpoint under 10 s live | Unproven | Code fix and local statement-count proof only (615 to 225 statements; control reads 300 to 10 or fewer). A live reading needs a deploy of this commit, which this task does not do. Remaining cost (866 KB body, per-case snapshot and staff reads) is a separate follow-up: paging below 50 needs a UI contract change |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset on revision 0000012 (0000272 note); enabling is an owner decision |

## Validation

Targeted tests: `tests.test_quality_sensors` (new `ListingReadCount`, 2 tests; the 300-statement case fails without the fix), `tests.test_assistants`, `tests.test_sensor_trend_summary`, `tests.test_iot_seed_to_quality_ui_bridge`, `tests.test_assistant_release` in `src/api`, and the core sensor and challenge tests. `ruff check`, ruff format check on changed files and `mypy` in `src/api` pass; `mypy` in `src/core` reports 3 errors in `telemetry.py` and `device_provision.py` (missing OpenTelemetry stubs, unused ignore) that are identical without this change. Tier FULL because source changed; the coordinator owns the gate.
