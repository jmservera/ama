# Plan
1. Live read-only proof on revision 0000339: queue order, state counts, hold timeline, display_state, Playwright desktop screenshot.
2. Apply the finance hold fix (unsent hold stays pending 900 s; failed span names hold code) with its tests from local commit 171607a38f, since live data still gains financial-held failed rows.
3. Run src/api and src/core targeted tests, mypy, ruff.
4. Write research note under docs/reference/research/, changes record with per-criterion table, log entry, commit. Tier FULL (src change); gate left to coordinator.
