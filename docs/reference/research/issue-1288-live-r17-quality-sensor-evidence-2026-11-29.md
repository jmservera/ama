---
title: Quality sensor values and review flag, seventeenth audit (Refs #1288)
description: Seventeenth audit of the demo Quality sensor integration; UI proof of retained readings and failure states, a diagnostic fix naming the rule that withholds a model output, criteria 4 and 8 still unproven.
ms.date: 2026-11-29
---

Scope: synthetic demo, desktop only. Follows the [sixteenth audit](./issue-1288-live-r16-quality-sensor-evidence-2026-11-29.md). Credentials were read at run time and never printed. Evidence: `.copilot-tracking/evidence/2026-11-29/issue-1288-live-r17/`.

## What the live run showed

* Playwright, signed in as the demo employee, opened ZF-2025-0030. The Home sensors tab listed 12 retained readings (13:00 to 16:00Z), latest 11.47 degC and 82.76 %RH from sensor `STQEOYP62W2`, labelled as a synthetic simulator reading. It carried an "out of date (older than 15 minutes)" alert and a note that readings are advice and do not change the case.
* The Quality and handover tab points to Home sensors and keeps acceptance human-only ("Nothing is accepted automatically").
* The AI assistance tab showed "Assistance unavailable: Assistance request timed out" with a manual route.
* The proactive scan enqueued a task for the case, but it went stale ("Permitted source changed") and was never dispatched. A human-requested task stayed pending with 0 attempts for over 30 minutes.
* Assistant reads intermittently returned 503 (`sql-write-lock-busy`). `job-live-receiver` failed with `SENSOR_SQL_UNAVAILABLE` at 16:00Z and 16:30Z, so no reading arrived after 16:00Z. Other coordinator workers share the demo SQL.
* The worker logs in the live image carried no failure cause.

## Defect and fix (source)

The r16 output was role-withheld, and nothing recorded which of three rules (forbidden phrase, withheld case value, regulatory guard) fired. `_output_violation()` now names the rule without the matched text, the proposal view exposes `role_withheld_reason`, and worker and scanner failures log `exc`, `cause` and `sqlstate`. Tests: `OutputWithholdRule`, `WorkerFailureReporting`. Not deployed.

## Live changes and reversal

Nine walkthrough env vars were set on `ca-cutover-test-demo-api` (revisions 207, 208) and removed (revision 209, `/healthz` 200). No throwaway resource exists. Task `8f3b068b` remains pending in the demo DB.

## Per-criterion status

| # | Criterion | Status | Limit |
| --- | --- | --- | --- |
| 3 | Snapshot IDs match the UI | Partial | r16 matched 10 of 12; r17 correlation never ran. |
| 4 | Proactive, durable, deduplicated, bounded | Unproven | No proactive dispatch; stale readings block it. |
| 5 | Finding, IDs, model, unapproved status | Partial | Finding withheld; rule unrecorded until the fix deploys. |
| 6 | Explicit failure states | Proven live | Screenshots in the evidence dir. |
| 7 | Local engineering evidence | Proven locally only | SQL and browser tests skipped. |
| 8 | Finite live walkthrough, visible flag | Unproven | Receiver SQL failure from 16:00Z; worker idle. |

Next: deploy the fix, restore the receiver, then rerun the walkthrough with fresh readings.
