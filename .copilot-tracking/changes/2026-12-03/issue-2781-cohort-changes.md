# Changes: issue 2781 live cohort

Tier: FULL classification (src/core change); targeted tests only.

Disclosure: two src/script edits were made once before this record existed, then reverted and redone after it (patch parked outside the repo).

## Live apply (done)

`tools/demo_consent_mix.py merge-apply --window-days 760` through /tmp/jobrun.sh: 10 declined, 10 granted of the 20 cohort plus ZF-2025-0355 granted; output `merged 21 audited changes 0`.

## Source changes (done)

* src/core sensor_map.summary: declined homes without readings read consent-withheld.
* scripts/demo/check_demo_baseline.py: GRANTED_STATES adds offline and future-dated.

Tests: `src/api` test_map_sensors (24 OK, new declined-without-readings case); `scripts/demo` test_check_demo_baseline (12 OK); core test_sensor_view_health and test_sensor_privacy OK; ruff clean; src/core mypy shows 3 pre-existing errors in 2 other files. No rpi-checks run.

Live check after the apply: 16 PASS, 1 FAIL (cohort mix 11/9 until the API image carrying the sensor_map fix is deployed), 3 BLOCKED, 2 NOT RUN.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| 20 homes in cohort | Proven (SQL, check) |
| 10 granted, 10 declined in store | Proven |
| 10/10 through the staff API | Unproven until deploy; code fix and tests done |
| 0030 granted, 0029 and 0031 declined | Proven (SQL) |
| 0355 readings present | Proven (check PASS, 12 readings) |
| Expiries to 2028-12-31 | Proven for consent controls and policy (2029-01-01); simulator control capped at 14 days, unprovable |
| Issue body criteria | Not read (GitHub rate limit); brief criteria used |
