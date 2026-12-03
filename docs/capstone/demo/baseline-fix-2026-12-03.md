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
