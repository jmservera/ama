---
title: Issue 1288 live changes
ms.date: 2026-11-29
---

Refs #1288. Tier FULL (src changed); full gate belongs to the coordinator, `rpi-checks.py --all` not run here.

## Changes

* `src/core/src/zava_forward/core/assistants.py`: `_migrate_with_backoff` retries start-up migration on the SQL write-lock error only (1, 2, 4 s) and logs `exc`, `cause`, `sqlstate` on final failure; other failures fail closed at once.
* `src/api/tests/test_assistants.py`: `MigrationLockBackoff` (3 tests).
* Live Azure: env vars added for the walkthrough were removed again (rev `0000200`, healthy). No throwaway resources.

## Validation run

* `test_assistants` 172 tests OK (71 skipped, SQL Server prerequisite absent); ruff check clean; `src/api` mypy clean; `src/core` mypy 3 pre-existing errors.
* Hosted CI for this local commit is not observed; SQL-backed tests did not run locally.

## Per-criterion result (unticked criteria)

| # | Criterion | Result | Evidence and limit |
| --- | --- | --- | --- |
| 3 | Snapshot consumes the identical retained IDs as the UI | Proven in part | Model request snapshot cited 12 `sensor:STQEOYP62W2:LIVE-...` IDs; 10 appear in the `/api/cases/ZF-2025-0030/sensors` view read earlier, 2 are newer readings that arrived after that read. No UI screenshot captured. |
| 4 | Proactive, durable, deduplicated, bounded | Unproven | Bounds observed (shared allowance exhausted); the one model call was `trigger: requested`. Proactive dispatch not seen. |
| 5 | Employee sees finding, cited IDs, model and version, unapproved status | Unproven in part | Model, release, `unapproved: true`, origin visible; finding text and cited IDs withheld for the Retrofit Programme Manager role. |
| 6 | Explicit failure states | Proven | `consent-withheld`, `disabled` with manual route, `suspended-before-dispatch`, schema unavailable, allowance exhausted all seen live. |
| 7 | Local engineering evidence | Proven locally only | Unit tests; SQL Server and browser checks skipped here. |
| 8 | Finite live walkthrough with visible attributed autonomous flag | Unproven | Simulator to Hub to SQL to read model to real model call proven (4189 tokens); visible autonomous flag not (output withheld, `autonomous` false). |

Why unproven: the allowance pool shared across authority labels was exhausted until about 14:48Z, and the role-withheld cause is unrecorded. Follow-up: surface the withholding reason.
