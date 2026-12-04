---
title: Quality sensor values and review flag, sixteenth audit (Refs #1288)
description: Sixteenth audit of the demo Quality sensor integration; the first real model call on retained readings, a start-up migration defect fixed, criteria 4 and 8 still unproven.
ms.date: 2026-11-29
---

Scope: synthetic demo, desktop only. Follows the [fifteenth audit](./issue-1288-live-r15-quality-sensor-evidence-2026-11-26.md). Credentials were read at run time and never printed. Evidence: `.copilot-tracking/evidence/2026-11-29/issue-1288-live29/`.

## What the live run showed

* The five assistants are `in force` and the main-branch SUS-1 override fix is live: the demo got past the earlier hold.
* Two demo opt-ins were missing on the app: `ZF_ASSIST_QUALITY_DEMO_SCHEDULE=synthetic-demo-only` and `ZF_DEMO_SENSOR_MODEL_DISPATCH=synthetic-demo-only`. Without the second, a proposal fails with "Captured sensor readings cannot be sent to a real AI model in this release".
* With a finite allowance (8 calls, 120000 tokens, 2 hours) and both opt-ins, `POST /api/assistants/quality-evidence/invoke` for ZF-2025-0030 returned 202 and the task reached `ready`. Model `gpt-4.1-nano-2025-04-14`, 3902 prompt and 287 completion tokens, serving attestation `matched`, release `demo-r14-2026-11-25`. `rai-metrics` tokens rose from 0 to 4189.
* The request snapshot cited 12 retained simulator reading IDs. Ten are in the sensors view read earlier; two are newer readings.
* The Retrofit Programme Manager saw "Held for roles with a recorded need": `role_withheld` true, `sensor_grounded` false, `autonomous` false. The `review_flag` still carried model, release, `unapproved: true`, origin `generative_model` and its effect text. Which rule withheld the output is not recorded.
* A second run was impossible: a new authority label inherits the most constrained live ledger, so the exhausted pool blocked it until about 14:48Z.
* UI screenshots were not captured: the Microsoft account picker plus single-page routing stopped the scripted case view from rendering.

## Defect and fix (source)

After a revision started during SQL write-lock contention, `Assistants.__init__` caught the migration error, set `sql` false for the life of the process and logged nothing. Every assistant call then returned "Assistant schema unavailable; operator migration required" (HTTP 503, then 400) until a manual revision restart. `_migrate_with_backoff` now retries only the write-lock error on SQL Server (1, 2, 4 s) and logs the exception type, cause class and SQLSTATE; other failures stay fail-closed. Tests: `MigrationLockBackoff` in `src/api/tests/test_assistants.py`. The fix is source only and not deployed.

## Live changes reverted

The nine variables added for the walkthrough were removed (revision `0000200`, `/healthz` 200). No throwaway resources were created.

## Result per unticked criterion

| Criterion | Result for the demo | Evidence and limit |
| --- | --- | --- |
| 3 Snapshot uses the identical IDs as the UI | Proven in part | 12 retained IDs in the model request, 10 matched against the sensors view; no UI screenshot |
| 4 Proactive, durable, deduplicated, bounded | Unproven | The one call was human-requested; allowance bounds observed |
| 5 Finding, cited IDs, model and version, unapproved status | Unproven in part | Metadata visible; finding text and cited IDs role-withheld |
| 6 Explicit failure states | Proven | Five distinct states seen live |
| 7 Local engineering evidence | Proven locally only | SQL Server and browser tests skipped without prerequisites |
| 8 Finite live walkthrough with visible attributed flag | Unproven | Data path and real model call proven; autonomous flag not visible |

Criteria 4 and 8 stay unproven. Follow-ups: surface the reason an output is withheld, and rerun once the shared allowance resets with a role that may see the finding.
