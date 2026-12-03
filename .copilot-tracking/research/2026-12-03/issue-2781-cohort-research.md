# Research: issue 2781 live cohort read (2026-12-03)

Research disposition: executed. Planning Readiness: Ready.

## Findings

* The issue body could not be read (GitHub GraphQL rate limit); criteria come from the task brief and docs/capstone/demo/demo-baseline.md.
* Live SQL (read-only probe through /tmp/jobrun.sh, no credentials printed): `sensor_consumer_control` held exactly the 20 documented cohort homes, 10 granted and 10 declined, 0030 granted, 0029 and 0031 declined, all window ends 2029-01-01T15:00:00Z (760 days). The per-home index also held 20 rows. The apply therefore did succeed; no cache, policy or simulator control held a different cohort.
* The "100 homes, 25 granted, 72 declined" reading is not reproducible with the repository check: `scripts/demo/check_demo_baseline.py` filters `/api/map?sensors=1` to the 20 COHORT_HOMES.
* Live check before any change: cohort 20, granted 8 (want 10), declined 9; states consent-withheld 9, fresh 7, no-readings 1, offline 3; ZF-2025-0355 consent-withheld, 0 readings.
* Cause 1 (check): `GRANTED_STATES` omits `offline` and `future-dated`, so three granted homes with old readings count as neither granted nor declined.
* Cause 2 (API): `sensor_map.summary` returns `no-readings` before consulting consent, so a declined home with no readings looks granted-without-data (the one no-readings home).
* Cause 3 (apply path): ZF-2025-0355 was outside the 20-home cohort, so it had no control and read `consent-withheld` although 1,505 readings exist.
* Simulator control (`live_control`) is capped at 14 days by design (`MAX_WINDOW`); it governs the generator run window, not consent expiry, and cannot be extended to 2028 without changing a safety bound. Not changed.

## Evidence

Probe scripts ran in job-tmp-jobrun (existing helper job, reused, not created). Outputs are quoted in the changes record.
