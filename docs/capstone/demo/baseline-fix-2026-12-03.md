---
title: Baseline fix for ZF-2025-0031, 3 December 2026
description: Before and after of the generator and document seed fix that pins the capstone demo case ZF-2025-0031 (issue 2782)
ms.date: 2026-12-03
---

Synthetic demo data only. Refs #2782. The baseline spec (`demo-baseline.md`, issue 2781) did not exist when this was written, so the target values come from the issue text and the runbook row for ZF-2025-0031; replace them with the spec once it lands.

## Before and after

Replay: seed 20260901, as-of 2026-10-13, fictional register (`docs/reference/research/issue-2782-baseline-fix-2026-12-03/gen_seed.py`).

| Field | Before | After |
| --- | --- | --- |
| Generated documents | EPC, Survey | EPC, Survey (now enforced; the build fails otherwise) |
| Live documents after `demo_document_seed` | All four kinds on a full-file position, so Design and Consent showed Have | EPC and Survey only; Design and Consent show Need; `repair-baseline` removes earlier seeded Design and Consent files |
| Assessment | Booked 2026-10-15 | Booked only; the pin drops any Attended Assessment appointment (the 2025 Retrofit assessment history is unchanged, so the generated output is the same) |
| Funding, resident decision | Not ready, Not yet asked | Same, enforced |
| Owner, status, next action | Owner PM-01 Helen Marsden; waiting on her | Same single owner on all three fields, enforced (live roster shows PM-01 as Aadi Kapoor) |
| Handoff to RC-01 (live: Miguel Garcia) | Offered, `offered_at` 2026-10-13T09:00 with no timezone, no `due_at` | Offered, `offered_at` as-of minus 5 days 09:00 Europe/London with offset, `due_at` 72 hours later in UTC; overdue and unconfirmed against the demo date |

## Time values

Option (b): the handoff dates derive from the `--as-of` date. With as-of 2026-12-14 the offer is 2026-12-09T09:00.

## Live apply (run 2026-12-03, owner-approved, demo only)

Applied to the live demo SQL store (database `retrofit`, resource group `ama`) through the existing job route (`/tmp/jobrun.sh` on the API image) between 12:56 and 13:05 UTC. Case and home ids only; evidence is in [issue-2782-live-apply-2026-12-03](../../reference/research/issue-2782-live-apply-2026-12-03.md).

| Item | Before | After |
| --- | --- | --- |
| ZF-2025-0031 checklist | EPC, Survey, Design, Consent all present (FAIL) | EPC and Survey present, Design and Consent absent (PASS) |
| ZF-2025-0031 waiting on | Helen Marsden | Aadi Kapoor (original value kept under `demo_baseline_pin`; audit row with reason `demo baseline reset`) |
| ZF-2025-0031 AI suggestions | check counted 1 disabled row (FAIL) | 0 unreviewed ready proposals (PASS); the check now ignores disabled, failed and reviewed ledger rows |
| ZF-2025-0029 sensor sharing | granted, employee view `ok` with 12 readings (FAIL) | declined, employee view `consent-withheld`, 0 readings (PASS) |
| Sensor cohort | check read all 100 map homes, 79 granted (FAIL) | the 20 spec homes: 10 granted, 10 declined (PASS) |
| Control expiry | policy window ended 2026-12-05T06:20Z | policy and the 21 cohort controls end 2026-12-21T12:50Z (read by SQL job; no API shows it, so the check row stays BLOCKED) |
| `assistant_events` prune | not run | not run: the table is an append-only ledger table, so rehearsal retry rows cannot be removed |

Method. `repair-baseline` now also pins `waiting_on` to the case owner. Consent changes use `SensorConsumer.set_home_consent` (audited, actor `demo baseline reset`), then `tools/demo_consent_mix.py merge-apply` extends the window and sets the cohort. `apply` was not used: it replaces every control, and 274 stored controls belong to homes outside the demo cohort, which stay untouched. Declined: 0029, 0031, 0054, 0101, 0113, 0119, 0122, 0151, 0152, 0153. Granted: 0030, 0032, 0041, 0090, 0098, 0111, 0123, 0141, 0148, 0150, and 0355 (outside the 20, kept granted with the window extended). Homes that had no control (0031, 0054, 0101, 0119, 0141, 0151) gained one; no consent audit row exists for a first creation.

Check result after: 32 PASS, 1 FAIL, 6 BLOCKED, 1 NOT RUN (before: 27 PASS, 7 FAIL, 5 BLOCKED). The remaining FAIL is the `job-live-simulator` digest row (outside this issue). `ZF-2025-0030 fresh` flapped to stale for one slot after the apply and was fresh again at 13:05Z.

## Tests

`src/core/tests/test_generated_dataset.py` (pin and as-of movement) and `src/core/tests/test_demo_document_seed.py` (EPC and Survey only, targeted repair).

Also `tools/test_demo_consent_mix.py` (merge keeps other controls, never shrinks the window) and `scripts/demo/test_check_demo_baseline.py` (cohort-only mix, ledger rows are not suggestions).
