# Details: issue 2956

* P1: `assistants.py` `transaction`: `started = time.monotonic()` before `_transaction()`; `_transaction` is a generator context, so the wait ends when it yields. Wrap so `observation.annotate(lock_wait_ms=...)` runs after entry.
* P2: `ai_consumption.py`: `_hold_for(records, now, rid)` returns `(reserved, held)`; `dispatch_check` calls it on a `reading()` connection with `_fetch(db, None)`, and again under `transaction()` using cached `_read` only when a hold was found.
* P3: tests in `src/core/tests` near the existing ledger/dispatch tests.
