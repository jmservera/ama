---
title: Issue 2781 live sensor cohort read, 2026-12-03
description: Why the live check misread the 20-home cohort after the consent mix apply, what was fixed and what remains
ms.date: 2026-12-03
ms.topic: reference
---

Synthetic demo data only. Evidence came from read-only SQL probes through the existing job helper (no credentials printed) and the baseline check run with the owner test user read at runtime.

## Findings

* Store state after the earlier apply: 20 controls and 20 per-home index rows, 10 granted and 10 declined; 0030 granted; 0029 and 0031 declined; every window end 2029-01-01T15:00:00Z. The apply was correct and no cache or policy held another cohort.
* The reported 100 homes (25 granted, 72 declined) did not reproduce: the repository check reads `/api/map?sensors=1` and keeps only the 20 listed cohort homes.
* Check before changes: granted 8, declined 9. Cause one: the check did not count `offline` homes as granted. Cause two: `sensor_map.summary` returned `no-readings` for a declined home that has no readings. Cause three: ZF-2025-0355 had no control, so it read `consent-withheld` despite 1,505 stored readings.
* Applied `merge-apply --window-days 760` with ZF-2025-0355 granted: `merged 21 audited changes 0`. Other controls unchanged.
* Check after the apply: ZF-2025-0355 readings present PASS (12 readings), 0030 fresh PASS; cohort mix still FAIL (granted 11, declined 9) because the deployed API image predates the `sensor_map` fix. The code fix passes its tests; deploying it is a separate step not taken here.

## Criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| Live cohort 20 homes | Proven | SQL probe: 20 controls; check cohort 20 |
| 10 granted, 10 declined | Proven in the store; unproven through the API | SQL 10/10; API shows 11/9 until the fix is deployed |
| 0030 granted, 0029 and 0031 declined | Proven | SQL probe |
| 0355 readings present | Proven | Check PASS, 12 readings |
| Expiries to 2028-12-31 | Proven for sensor consent controls and policy (2029-01-01T15:00:00Z) | SQL probe |
| Simulator control expiry | Unproven by design | `live_control.MAX_WINDOW` caps it at 14 days; not changed |
