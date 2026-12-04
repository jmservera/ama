---
title: Issue 2599 r4 research
ms.date: 2026-12-01
---

Refs #2599, round r4. Disposition: executed. Planning Readiness: Ready. Synthetic desktop demo; Azure not touched in this round.

## Measurement

SQLite trace counter on `Assistants._listing` (5 homes, 20 tasks, `ListingReadCount` seed): 225 statements. Per-task and per-listing repeats:

| Statement | Count | Cause |
| --- | --- | --- |
| `SELECT body FROM staff WHERE email=?` | 29 | `authorize` once per capability, and again per (capability, case) |
| `SELECT body,state,... FROM assistant_tasks WHERE id=?` | 20 | `_row` per task, after the id listing query |
| `assistant_events` page read | 20 | one per task |
| `COUNT(*) FROM assistant_events` | 20 | one per task |
| `SELECT body FROM cases WHERE id=?` | 20 | `authorize` per (capability, case) |
| `now()` | 14 | quality snapshot per case |

The first five rows total 109 of 225 statements here, about 5 per task, and more on the live data where tasks spread over more cases. Each is a network round trip on Azure SQL.

## Design findings

* Memoise raw staff and case rows per listing (parse per use, so callers never share a mutable object; the per-capability role, scope and revocation checks still run for every capability).
* Fetch the full task row in the listing query itself; `_row` is kept for other callers.
* Read the 50 most recent events and the total for every listed task in one windowed statement (`ROW_NUMBER` and `COUNT` over `task_id`), valid on SQLite 3.25+ and SQL Server.
* Timing: span-only `telemetry.stage` with a closed stage vocabulary; no meter instrument, no event field, no free text.
* `sensor_consumer.py` untouched.

## Acceptance criteria status (issue 2599)

| Criterion | Status |
| --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven in earlier rounds (#2650, #2656); unchanged here |
| rai-metrics clean 24 h metrics | Unproven: needs the 24 h window to age out; no code change here |
| Proposals under 10 s live | Unproven: needs a deploy of this commit; deploying is outside this task |
| Agents standby explained | Proven (explained) in earlier rounds; unchanged |
