# Changes 2026-12-07: issue 2773 live pass r6

Status: complete. Tier FULL for the src change (basis: src/core isolation control changed). Local commit only; `rpi-checks.py --all` not run (the coordinator owns the gate); hosted CI unobserved. Not pushed.

## Files
* src/core/src/zava_forward/core/projection.py: `finance.commitments.*.status` (`raised`, `approved`, `cancelled`) added to `_WORKFLOW_LABELS`.
* src/core/tests/test_reference_grounding.py: `test_a_closed_commitment_status_is_not_withheld_but_other_values_are` (fails without the change, passes with it).
* docs/reference/research/2026-12-07-issue-2773-live-r6.md and folder: note and evidence (6-question judged run, 8-day withhold table, capture kinds).
* docs/reference/README.md, docs/reference/log.md: index and log entries.

## Validation
* `tests.test_reference_grounding`: 49 tests OK; new test fails without the fix (checked with the projection change stashed).
* ruff check clean on both files; mypy 3 errors identical to baseline (OpenTelemetry stubs, one unused ignore). Full src/core and src/api suites not run in this pass.
* Azure: evaluator `zava-staff-grounding-2773-r6` v1 and evaluation `eval_4005c1ec...` created and deleted (checked); no other resource. Credentials read at runtime, never printed.

## Per-criterion table
| Criterion | Status | Evidence |
| --- | --- | --- |
| Find the last 3 evals and the 70% 30-case run | Proven | 2026-12-03 first note |
| Explain why the last 3 were worse | Proven (design plus logs) | first note, r4, r6 |
| Run 5 to 10 more | Proven: 12 across five passes; 1 here (5 of 6) | summary_r6_subset6.json |
| Do not revert relaxations | Proven (diff) | git diff |
| Do not break chat/telemetry/isolation | Proven for targeted tests only; broad suites and hosted CI unobserved | validation above |
| Grounded answers published again live | Proven on 0000370 (6 of 6) | live-capture2-kinds.json |
| Invoice, route, document source withholds gone live | Proven (negative result, 0000348 to 0000370) | withholds-by-revision-8d.tsv |
| Commitment status withhold gone | Unproven: fix local, not deployed | test |
| Reach 21/30 | Unproven: demo AI allowance blocks a full capture; subsets not comparable | capture 1 |
| Answer quality (SG-014 date vs validity) | Observed, not fixed | judge reason |
