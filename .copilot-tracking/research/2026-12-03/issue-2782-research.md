# Issue 2782 research: pin ZF-2025-0031 in the generator and seed

Date: 2026-12-03. Task `issue-2782`. Disposition: executed. Planning Readiness: Ready.

## Findings

* `docs/capstone/demo/demo-baseline.md` (issue 2781, still open) is absent. Assumed baseline for ZF-2025-0031, taken from the issue 2781 body and the runbook row at `docs/capstone/demo/runbook.md` line 131:
  * EPC and Survey documents present; Design and Consent shown as Need.
  * Assessment not done (no completed Assessment visit; the forward booking stays Booked).
  * Funding and resident agreement blocked (`funding_ok` false, decision Not yet asked).
  * Owner, status (`waiting_on`) and next action all the demo owner (generator code PM-01, named Helen Marsden in the generator and shown as Aadi Kapoor on the live roster).
  * Handoff to the coordinator (RC-01, shown as Miguel Garcia live) is Offered, unconfirmed and overdue against the demo date.
* Replay with seed 20260901, as-of 2026-10-13 and the fictional register (`gen_seed.py` in the evidence folder) shows ZF-2025-0031 is Kevin Bell, Flat, "Waiting for block programme", 212 days, matching the runbook.
* Gaps in the generated case: handoff `offered_at` is a naive wall time with no `due_at`, so it is never overdue or even timed (the live `demo_handoff_due_seed` patched this after the fact); it has an Attended "Retrofit assessment" in 2025 plus a Booked "Assessment" on the as-of date + 2 days; documents already hold only EPC and Survey.
* Live drift: `demo_document_seed` (issue 2767) stores all four files on position-based cases. ZF-2025-0031 lands at a position that is not a gap, so live shows Have for Design and Consent, contradicting the baseline.

## Decisions

* Add a deterministic baseline pin for ZF-2025-0031 only, applied at the end of `enrich` in the generator, with dates relative to as-of (option b).
* Make `demo_document_seed` skip Design and Consent for ZF-2025-0031 and add a `repair-baseline` subcommand that removes only seeded Design and Consent records on that case (compensating, marker based, no ledger edit).
* Live mutation is not performed; the coordinator applies the reset later. Only read-only checks are in scope.
* The "Assessment Done" item is interpreted as: no Assessment-type appointment with outcome Attended on the case. The pin converts none of the 2025 Retrofit assessment history; it only guarantees the forward Assessment stays Booked.

## Acceptance criteria

The issue body has no tick list; its criteria are: generator/seed fix, extended `test_generated_dataset.py`, and `docs/capstone/demo/baseline-fix-<date>.md` with before and after. Each is proven in the changes record.
