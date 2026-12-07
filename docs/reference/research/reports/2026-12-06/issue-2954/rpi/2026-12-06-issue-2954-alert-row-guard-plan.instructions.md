# Plan: issue 2954 alert row budget guard (2026-12-06)

* Phase 1: add `ALERT_WINDOW` (900 s) and `ALERT_ROWS_PER_WINDOW` (25) to `ai_consumption.py`; `Consumption._event` skips an alert ledger row when the cached partition already holds that many alerts for the same owner, reason and route inside the window; count skips in `alert_rows_suppressed`.
* Phase 2: regression tests in `src/core/tests/test_ai_consumption.py`: a burst of held attempts writes at most the cap in alert rows, still raises the hold each time, still logs each breach; a different reason or a later window writes again; no limit constant changes.
* Phase 3: run `src/core` ai-consumption tests, related api/agents alert tests, mypy and ruff for `src/core`.
* Out of scope: live limits, cap raise, deployment, scanner scheduling.
