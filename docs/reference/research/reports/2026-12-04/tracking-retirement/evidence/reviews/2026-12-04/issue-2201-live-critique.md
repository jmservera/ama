# Plan critique (single pass)

Execution: executed once on the final candidate plan. Verdict: proceed with amendments applied directly.

* Retrying LOCK_BUSY is safe: the 50002 error is raised by BEGIN before any statement, so no write is repeated. COMMIT-time failures stay SENSOR_COMMIT_UNCERTAIN and fatal. Applied.
* Unbounded busy retry could spin: bounded by the deadline through `_bounded` and a sleep clamped to the remaining window. Applied.
* A watchdog os._exit skips cleanup; acceptable because it only fires after window plus grace, when the run is already lost, and the exit code is distinct (3). Applied.
* Changing `_Conn` for a driver statement timeout is rejected: shared with the application store and the mssql_python timeout semantics are unverified. Deferred as follow-up.
* The trigger check must not loop-recreate: the CHARINDEX test is on the fixed text, so one refresh. Applied.
No conflict with confirmed owner decisions.
