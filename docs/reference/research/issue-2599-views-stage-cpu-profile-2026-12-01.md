---
title: Issue 2599 listing views stage CPU profile and fix (2026-12-01)
description: cProfile of the seeded proposals listing, the CPU hot paths in the views stage, the fix, and a per-criterion table
ms.date: 2026-12-01
---

Scope: synthetic desktop demo. Local profile only; nothing deployed or changed in Azure. Refs #2599. Follows [the live stage split on revision 0000275](./issue-2599-live-stage-split-revision-0000275-2026-12-01.md), where `listing.views` took 99.6 percent of a 29 to 32 s request at about 1 vCPU. `sensor_consumer.py` is untouched.

## Profile (cProfile, `AssistantService._listing`, `ListingReadCount` seed)

The seed lists 20 tasks over five cases (the base fixture has no more cases, so the 50-task live page is not reproduced). Evidence outside the repository: `/home/azureuser/.local/share/ama/phase-witness/2599-live-20261201T050350Z/profile-before.txt` and `profile-after.txt`.

| Hot path | Before | Cause |
| --- | --- | --- |
| `ai_registry.get` via `tasks()` | 40 calls, 560 entry builds, 0.128 s (43 percent) | Each lookup built all 14 registry entries with a deepcopy of the monitoring declaration to return one |
| `projection.withheld_scope_values` and `withheld_case_values` | 20 calls, 0.096 s (32 percent) | Recomputed per task although the result depends only on user and case (and capability) |
| JSON, regex | not significant | |

## Fix

* `ai_registry.get` builds only the requested entry; `tasks()` output and order are unchanged.
* `_view` memoizes the role-withheld values per listing: scope values by case, case values by capability and case.

## Result (same seed, same machine)

| Measure | Before | After |
| --- | --- | --- |
| Function calls | 988,081 | 331,812 |
| Listing wall time | 0.32 s | 0.18 s |
| `_entry` builds | 560 | 40 |

Regression guard: `ListingReadCount.test_listing_cpu_work_is_per_case_not_per_task` bounds scope computations by the number of cases and entry builds by four per task (deterministic, not wall-clock). `test_ai_register_completeness` checks that `get` equals the `tasks()` entry for every id.

The remaining cost is mostly deepcopy in `project_case_visibility` and `normalize_visibility_text`, now once per case rather than once per task. Live gains scale with case size and task count but have not been measured live.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven earlier, unchanged | Earlier notes (#2650, #2656) |
| rai-metrics returns clean 24 h metrics | Unproven | Live `blocked`, persisted 14,988 over 10,000 at 0000275; no change here |
| Proposals under 10 s live | Unproven | CPU hot path fixed locally (0.32 to 0.18 s on the seed); needs a gated deploy and live re-measure, not done |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset |
