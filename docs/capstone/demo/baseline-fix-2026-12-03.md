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

## Live apply (not run here)

The coordinator runs the reset. For documents: `python -m zava_forward.core.demo_document_seed repair-baseline` with `ZF_STORE=mssql`. Counts only; it removes marked Design and Consent records on ZF-2025-0031 and nothing else. Handoff times on live stay under `demo_handoff_due_seed`.

## Tests

`src/core/tests/test_generated_dataset.py` (pin and as-of movement) and `src/core/tests/test_demo_document_seed.py` (EPC and Survey only, targeted repair).

## Full-cycle check and reset dry run (issue 2786)

Refs #2786. Run on 2026-12-03 from 12:25Z against `ca-cutover-test-demo-api` revision `0000328` (commit tag 22de5901d). `make` is not installed on the run host, so the underlying commands ran: `python3 scripts/demo/check_demo_baseline.py` and `python3 scripts/demo/reset_demo_baseline.py --target demo --prune-retry-events`. Nothing was applied. The evidence note is [issue-2786-live-2026-12-03.md](../../reference/research/issue-2786-live-2026-12-03.md).

| Step | Result |
| --- | --- |
| Check (read-only) | 28 PASS, 6 FAIL, 5 BLOCKED, 1 NOT RUN; exit 1 |
| Reset dry run, run id 20261203T122756Z | Exit 1; plans 3 proposal rejections on ZF-2025-0029 and 3 on ZF-2025-0031 (`demo reset`); no write |
| Apply | Not run (owner instruction for this task); the coordinator runs it |
| Re-check after apply | Not run |

Drift still open after the 2782 pin:

* ZF-2025-0031: Design and Consent read as present; waiting on Helen Marsden instead of Aadi Kapoor; 1 AI proposal where 0 is required.
* ZF-2025-0029: sensor sharing granted with 12 readings visible to staff.
* Sensor cohort reads 100 homes with 79 granted, not 20 homes with 10 granted; control expiry cannot be read.
* AI release expiry cannot be read; the upper bound from the version date is before the demo.
* Deployment: `job-live-simulator` has no image digest and the API image carries no build commit.

Passing: Aadi Kapoor as Retrofit Programme Manager with 133 cases, handoff overdue and unconfirmed against the demo date, law store at 16 sources and 1,313 provisions, and the wow figure feasible (N 4, X 3, includes ZF-2025-0031).

Owner decisions: `assistant_events` prune approved through `--prune-retry-events`, but the script accepts the flag and deletes nothing, so the approval is not yet acted on; dates are seeded relative to the demo date; `DEMO-PROFILE-RELEASE-2701` is never re-issued. Next step for the coordinator: apply the reset, run the manual repository tools with the SQL principal, then re-check.
