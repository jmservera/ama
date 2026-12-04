# Details r2: issue 2599

Phase 3. Files: src/core/.../assistants.py (`listing`, `_listing`, `rai_metrics`), src/core/.../assistant_release.py (`SKIPPED`, `read_only` yields the skipped list). Success: listing never enters `transaction()` unless a revocation was skipped; a test records that `_transaction` is not entered and that, with a bound release drift, the write path runs and the revocation is stored. Existing listing and forecast tests stay green.
Phase 4. Research note records live numbers, the table of criteria and what stays unproven (live latency, clean 24 h metrics, firewall-blocked event breakdown).
