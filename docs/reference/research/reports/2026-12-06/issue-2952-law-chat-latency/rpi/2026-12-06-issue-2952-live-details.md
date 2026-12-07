# Details: issue 2952

* P1/P2: src/core ai_consumption.py. Existing strict ledger tests still expect "immutable"; the subclass keeps ValueError.
* P3: src/core chat_panel.py finalize. A legacy chat:{tid}:{seq} row has a different id and root, so it cannot collide.
* P4: core test_ai_consumption (conflict test), core test_chat_panel (conflict keeps answer, id assertion), api test_ai_consumption_api (id assertions).
* P5 rationale: dispatch_check holds BEGIN IMMEDIATE on every model call, but a lock-free read can block on uncommitted writers at MSSQL READ COMMITTED and inverts with Consumption._cache_lock. Deferred.
