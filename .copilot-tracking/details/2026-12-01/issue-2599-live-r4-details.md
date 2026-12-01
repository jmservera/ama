---
title: Issue 2599 r4 details
ms.date: 2026-12-01
---

* Step 1: `stage(name)` in `src/core/src/zava_forward/core/telemetry.py`; attribute `zf.stage`; INTERNAL span; no-op without a runtime or when suppressed.
* Step 2: `authorize(..., once=None)`; keys `("staff-row", email)` and `("case-row", id)` hold raw JSON strings.
* Step 3: `_events_page(db, tids)` returns `{tid: (events, total)}`; `_view(..., preloaded=None)` consumes `row` and events so `detail()` and other callers keep their path. The window query aliases its subquery for SQL Server.
* Step 4: tests in `src/api/tests/test_quality_sensors.py` (`ListingReadCount`) and `src/core/tests/test_telemetry.py`.
