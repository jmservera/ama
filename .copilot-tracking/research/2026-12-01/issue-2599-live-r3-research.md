---
title: Issue 2599 r3 research, proposals listing latency (54-60 s on revision 0000272)
ms.date: 2026-12-01
---

Disposition: executed. Planning Readiness: Ready. Task: find the slow path in `Assistants.listing` after the write lock was removed (#2656), measure it locally with a query counter, fix it, no `sensor_consumer.py` change. Prior live evidence: `docs/reference/research/issue-2599-recheck-revision-0000272-2026-12-01.md` (031301Z worktree): 54-60 s, 866,260 bytes, no long `db.transaction` span.

## Findings

* The handler (`server.py` `/api/assistants/proposals`) only calls `Assistants.listing`; there is no per-item work in the API layer.
* `_listing` selects up to 50 task ids, then `_view` per task. A memo (from #2650) already shares `authorize`, `snapshot`, `admission` and `release_reference` per case or capability.
* Not memoised: `_view` calls `_withhold_sensors` -> `_sensors_granted` -> `sensor_view.consent` for every quality-evidence task. `consent` -> `_controls` runs a bounded home index read, a marker read, a guard check, two table `COUNT(*)` reads, then one `SELECT body FROM sensor_consumer_control WHERE sensor_id=?` per control (up to `CONTROL_MAX` = 100 per home) in a Python loop. `capture_source` (once per case through the memo) repeats the same consent read.
* On a networked SQL server each statement costs a round trip, so a listing of up to 50 tasks with 100 controls per home runs thousands of sequential statements. That fits 54-60 s with no long transaction span and an 866 KB body (about 17 KB per task, mostly snapshots).

## Local measurement (SQLite, query counter via `set_trace_callback`, `_listing` on the read connection, 5 cases, 20 tasks)

| Setup | Statements | Notes |
| --- | --- | --- |
| No sensor controls | 155 | 29 staff reads, 20 task rows, plus 20 event reads and counts |
| 40 controls per home, readings seeded | 615 | about 400 are per-sensor `sensor_consumer_control` body reads |
| 30 controls per home (test fixture) | 300 control-body reads | grows with controls and with tasks per home |

Local wall time stays near 0.1 s because SQLite has no network latency; the evidence is the statement count, not the seconds. Live seconds are not reproducible locally and are stated as such.

## Hypothesis status

The statement-count cause is proven locally. That it is the dominant live cost is inferred (no live profiler, SQL firewall refuses direct access); live verification needs a deploy, which this task does not do.

## Scope

Fix in `sensor_view._controls` (batch the control-body read) and `Assistants._view` (consent once per home per listing through the existing memo). No `sensor_consumer.py` change, no paging change (the 50-row page and cursor are kept), no weakening of consent: declined or unknown consent still withholds.
