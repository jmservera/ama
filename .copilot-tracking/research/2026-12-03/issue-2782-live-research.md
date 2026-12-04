---
title: Issue 2782 live apply research
ms.date: 2026-12-03
---

Task: apply the baseline fix to the live demo SQL store. Disposition: executed. Planning Readiness: Ready.

## Evidence (read-only, 2026-12-03 12:33-12:55 UTC)

* `check_demo_baseline.py` before: 27 PASS, 7 FAIL, 5 BLOCKED. FAIL rows in scope: ZF-2025-0031 checklist (Design and Consent present), ZF-2025-0031 "0 AI suggestions", ZF-2025-0029 sensors, sensors cohort mix. Raw copy: `/tmp/w2782/before-check.txt`.
* Dry run of `reset_demo_baseline.py`: manual findings for the 0031 checklist, waiting on Helen Marsden, 0029 sharing granted, cohort not read.
* Live job `job-tmp-jobrun` (API image, store `retrofit`, read only): case 0031 holds seeded EPC, Survey, Design and Consent records (marker `demo_document_seed`); owner Aadi Kapoor, `waiting_on` Helen Marsden. Sensor policy window ends 2026-12-05T06:20Z. 288 controls (262 granted, 26 declined), all ending 2026-12-05. Six cohort homes have no control (0031, 0054, 0101, 0119, 0141, 0151). 0029 is granted. 274 controls belong to homes outside the allowlist.
* `assistant_events` is an `APPEND_ONLY_LEDGER_TABLE` with 58,776 rows. SQL refuses delete and update by design.
* `/api/assistants/proposals` for 0031 lists 29 rows: disabled, failed and 3 rejected; none is `ready` and unreviewed. The check counts every row, so it can never reach 0.
* Map states of the 20 spec homes: 5 consent-withheld (no control), 2 no-readings, 7 fresh, 6 stale. The check counts all 100 map homes as the cohort, not the 20 in the spec.

## Findings

1. Documents: `demo_document_seed repair-baseline` already exists in the deployed image and removes seeded Design and Consent from 0031 only. It does not fix `waiting_on`; nothing in the staff API does. Add a marked pin of `waiting_on` to the case owner inside `repair_baseline`, with an audit row.
2. Sensors: `tools/demo_consent_mix.py apply` replaces all controls with the cohort, which would drop 274 controls outside the allowlist and change telemetry acceptance. A merge mode that changes only the cohort homes and 0355 is needed.
3. Mix: demo-baseline.md lists 20 homes and also wants 0355 granted. 0355 is outside the 20; treat it as an extra granted allowlisted home whose window is extended. Declined homes must have readings to read as consent-withheld (a declined home with none reads no-readings, which the check counts as granted). Plan: declined 0029, 0031, 0054, 0101, 0113, 0119, 0122, 0151, 0152, 0153; granted 0030, 0032, 0041, 0090, 0098, 0111, 0123, 0141, 0148, 0150 (0141 and 0148 have no readings, so the flip of 0148 is invisible).
4. Window: the planner fixes 13 days; use `--window-days 18` so the end is 2026-12-21T12:xx, at or after the 2026-12-21T00:00Z target.
5. Check fixes: count only the 20 spec homes for the mix; count only `ready` unreviewed proposals as AI suggestions; the reset script lacks `X-ZF-CSRF` on writes.
6. Prune (item 4): impossible without disabling the ledger, which the brief and spec forbid. Report as unproven, keep as a no-op.
7. Non-cohort controls keep their own end (2026-12-05) and expire; not touched.

Acceptance criteria of #2782 (no checkboxes in the body): generator and seed fixed (merged in #2788), test extended, baseline-fix doc with before and after, and 0031 matching baseline. Live proof goes in the changes record.
