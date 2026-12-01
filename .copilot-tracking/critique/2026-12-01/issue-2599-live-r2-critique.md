# Critique r2: issue 2599 (executed once, independent rubber-duck)

Verdict: Reject the first proposal (listing and rai_metrics under `_read_connection` + `rel.read_only()`), accept with conditions the revised one below. Execution: done once.

Findings and dispositions

* Lost release invalidation (assistant_release.py:85): read-only suppresses durable revocation and its audit event; an A to B to A binding flip before dispatch could let an old release through. Applied: `rel.read_only()` now records skipped invalidations; when any, `listing()` repeats the read under the write transaction, so revocation stays durable. Test A to B drift.
* Inconsistent authorization and consent across autocommit statements (assistants.py:2304, sensor_view.py:188): accepted as a limitation. A listing is a point-in-time display; every mutating action re-authorizes inside its own write transaction. Recorded as unproven on a live MSSQL concurrent-revocation race.
* rai_metrics is one SELECT: moved to the lock-free read connection without `read_only()`. Accepted.
