# Review (single pass, 2026-12-04)

Execution: executed once. Outcome: conformant with routed follow-ups. Boundary: working tree diff against 94115d7d3b.

* Collation fix touches only the trigger text; SQL-backed verification was impossible here (no SQL Server), so the fix is proven by SQL text assertions only. Routed: verify after deployment.
* Busy-lock retry is bounded by the window deadline and unbounded runs stay fatal. No material finding.
* Watchdog is cancelled on every exit path of main, so tests and normal runs are not killed.
* Follow-ups: (1) driver statement timeout in _Conn, (2) deploy and observe three scheduled runs, (3) read lock holders from inside the VNet.
