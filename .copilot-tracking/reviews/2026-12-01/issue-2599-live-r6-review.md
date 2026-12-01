# Issue 2599 r6 review (executed once)

Outcome: conformant with stated limits.

* Equality: listing views equal `detail` for eight homes including a declined consent home; fail-closed consent preserved (prefetch miss falls back per home).
* Scope: `sensor_consumer.py` untouched; no meter or event field; span-only `listing.prefetch`.
* Cross-check: the new test fails on the pre-change source.
* Limits: SQLite only (window functions and `IN` chunking not run on Azure SQL); live latency unproven; 46 cases are clones of one fixture case.
* Routed follow-up: gated deploy and live re-measure of proposals latency.
