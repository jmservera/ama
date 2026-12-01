# Details: issue 2599

* Phase 1: `_bounded_delay(base, failures, cap)` in assistants.py; first failure delay equals the old fixed value so existing tests hold.
* Phase 2: `_requeue_budget` counts `disabled` and `stale` ledger events for the task; only mode `proactive` is limited.
* Phase 3: three tests in `ScanInvocationEvents`.
* Not changed: audit reconciliation, MAX_CHECKPOINT, sensor_consumer.py, Azure estate.
