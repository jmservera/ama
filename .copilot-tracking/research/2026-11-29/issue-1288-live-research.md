---
title: Issue 1288 live research
ms.date: 2026-11-29
---

Research disposition: executed. Planning Readiness: Ready.

## Evidence

* Prior audits: `docs/reference/research/issue-1288-live-r15-quality-sensor-evidence-2026-11-26.md` (SUS-1 override defect, fixed in main as #2405) and main's #2544 demo opt-in.
* Live demo API `ca-cutover-test-demo-api` healthy; five assistants `in force`; home ZF-2025-0030 had `state: ok` retained simulator readings.
* Two further opt-ins were missing live (`ZF_ASSIST_QUALITY_DEMO_SCHEDULE`, `ZF_DEMO_SENSOR_MODEL_DISPATCH`); once set, `POST /api/assistants/quality-evidence/invoke` reached the real model (3902 prompt, 287 completion tokens, serving attestation `matched`, 12 retained reading IDs cited in the snapshot).
* Output shown to the Retrofit Programme Manager was replaced by the role-withheld text; `autonomous` false, `sensor_grounded` false. Cause unrecorded.
* Defect found: after a revision start during SQL write-lock contention `Assistants.__init__` swallowed the migration error, disabled the whole assistant layer for the process life ("Assistant schema unavailable") and logged nothing. A revision restart cured it.
* Shared allowance pool exhaustion blocked further calls until about 14:48Z; no second run was possible in the window.

## Evidence files

`.copilot-tracking/evidence/2026-11-29/issue-1288-live29/` (scripts, scrubbed JSON, Azure set and revert logs).

## Planning readiness

Ready: fix the migration swallow with bounded lock back-off and a cause-only log; record criteria 4, 5 (finding text) and 8 as unproven.
