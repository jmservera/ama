# Details: issue 2954 alert row guard

Phase 1. `_event` already receives every alert write (reserve_in, dispatch_check, complete_in). Callers read the partition in the same transaction, so `self._rows` (cache of `(at, id, body)`) is current. Count entries from the end while `at >= now - ALERT_WINDOW`, matching `kind == "alert"`, owner, reason, route. Return before `port.event` when count >= cap. Keep the `LOG.warning` line before the check so logs stay complete.
Best effort across processes: another replica may add a few rows; the bound is per process view, not a hard global cap.

Phase 2. Use the existing test harness in test_ai_consumption.py to build a ledger without an authority, call reserve repeatedly (authority-unknown), then count alert rows.

Phase 3. Commands: `cd src/core && python3 -m unittest tests.test_ai_consumption -q`, `python3 -m mypy`, `python3 -m ruff check`.
