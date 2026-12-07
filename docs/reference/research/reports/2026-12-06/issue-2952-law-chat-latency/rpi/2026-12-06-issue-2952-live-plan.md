# Plan: issue 2952 law-chat latency and repeat-ask 400 (demo)

Post-critique plan. Details: details/2026-12-06-issue-2952-live-details.md

* [x] P1 Add AttributionConflict(ValueError) in ai_consumption.py, raised by Consumption.output for the immutable case only.
* [x] P2 publish_output returns status "conflict" instead of raising; chat finalize keeps the delivered answer and records financial_attribution.
* [x] P3 Make the chat output id root-scoped: chat:{tid}:{meter_root} (a repeat ask has a new root, so no collision with an earlier row).
* [x] P4 Regression tests; update id assertions in core and api tests.
* [ ] P5 Deferred (not implemented): lock-free dispatch_check, lock-wait instrumentation. MSSQL isolation risk cannot be validated locally.
