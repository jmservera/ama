# Changes 2026-12-04: issue 2773 live pass r4

Status: complete. Tier: FULL for the src change (local commit only; `rpi-checks.py --all` not run, the coordinator owns the gate). Not pushed.

## Files
* src/core/src/zava_forward/core/projection.py: `_is_closed_workflow_label` exempts `received|matched|exceptions` at finance.invoices.*.status and `complaint` at service_requests.*.route from the other-case value screen.
* src/core/tests/test_reference_grounding.py: `test_a_closed_workflow_label_is_not_withheld_but_other_values_are` (fails without the change, passes with it).
* docs/reference/research/2026-12-04-issue-2773-live-r4.md and folder: note and evidence (log aggregates, per-kind capture, two judged result files).
* docs/reference/README.md, docs/reference/log.md: index and log entries.

## Validation
* `tests.test_reference_grounding`: 44 tests OK. New test fails without the fix.
* ruff check clean on both files; mypy 3 errors, identical to baseline (OpenTelemetry stubs, one unused ignore).
* Full src/core discovery: 4659 tests, failures 36, errors 22. Modules: test_device_registry_azure (54, missing Azure SDK), test_telemetry (2, OpenTelemetry stubs), test_discovery_assistant_demo (1, identical with the change stashed), test_priority_order (1, passes in isolation, not related to projection). None touches the change. src/api suite and hosted CI not run here.
* Azure: evaluator version 10 registered and deleted; no other resource created. Live capture used the test user; no credential printed.

## Per-criterion table
| Criterion | Status | Evidence |
| --- | --- | --- |
| Find last 3 evals and the 70% 30-case run | Proven | 2026-12-03 first note |
| Explain why the last 3 were worse | Proven (design) and by logs | first note, r4 note |
| Run 5 to 10 more | Proven: 11 total, 2 this pass (9/26, 10/26) | results_r1_*.json |
| Do not revert relaxations | Proven (diff) | git diff |
| Do not break chat/telemetry/isolation | Proven for targeted tests; broad suite failures pre-existing/unrelated; hosted CI unobserved | validation above |
| Grounded answers published again live | Proven on 0000344 (10 of 26) | live-capture-kinds.json |
| 6/8-char withholds gone live | Proven (negative result) | withholds-by-revision.tsv |
| 10-char invoice status, 9-char route withholds | Values inferred (Exceptions, Complaint); fix local; live removal unproven until deploy | test, logs |
| Reach 21/30 | Unproven, not expected | judge reasons |
| Answer quality (consultation as current, embedded instruction, version mismatch) | Observed, not fixed | result files |
