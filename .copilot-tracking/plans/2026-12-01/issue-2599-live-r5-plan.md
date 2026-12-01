# Plan r5

* [x] 1 Build only the requested registry entry in `ai_registry.get` (builders map shared with `tasks`).
* [x] 2 Memoize `withheld_scope_values` per case and `withheld_case_values` per capability and case inside `_view` via `once`.
* [x] 3 Tests in src/api/tests/test_quality_sensors.py (`ListingReadCount`) and a registry equality test; run core registry and api sensor tests, mypy, ruff.
* [x] 4 Re-profile, record before and after, research note under docs/reference/research/, index and log.
Tier: FULL (src change); the coordinator runs the gate, rpi-checks --all is not run here.
