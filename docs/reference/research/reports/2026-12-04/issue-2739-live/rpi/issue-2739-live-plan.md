---
title: Issue 2739 plan
ms.date: 2026-12-04
---

Critique (one pass, final candidate): verdict approve with direct dispositions. Risk 1: retrying a settlement could hide a fail-closed case; disposition: retry only on the write-lock timeout, once, and a settlement at or after 40 s is still held (tested). Risk 2: widening telemetry reason vocabulary; disposition: one new content-free code `sql_write_lock_timeout`. Risk 3: sibling diff also removes `meter_use`; disposition: do not port, out of scope.

* [x] P1 `Consumption.complete` retries once on `is_write_lock_busy`.
* [x] P2 `telemetry._exception_error` returns `sql_write_lock_timeout` for the 50002 text.
* [x] P3 Unit tests for both, README note, research note, index and log.
* [x] P4 Targeted tests, mypy, ruff; full tier classification (src change), no `--all`.
