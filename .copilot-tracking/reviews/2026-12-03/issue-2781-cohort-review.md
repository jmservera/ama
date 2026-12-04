# Review: issue 2781 cohort (single pass)

Execution: done once. Outcome: conformant with routed work.

* Fix is fail-closed: only an explicit declined verdict changes the no-readings state; granted and unknown behave as before.
* Disclosed process slip: edits preceded the changes record once and were redone after it.
* Routed: deploy the API image carrying the sensor_map fix, then re-run the check to prove 10/10 through the API (rank 1); issue body criteria were not readable (rate limit) (rank 2).
