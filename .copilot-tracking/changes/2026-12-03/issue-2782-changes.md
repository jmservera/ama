# Changes issue 2782

Tier: FULL (src code changed). Hosted CI and the coordinator's gate are not run here; `rpi-checks.py --all` was not run.

## Files

* support/synthetic-data/.../generator/zf_mvp_coverage.py: `pin_demo_baseline` called at the end of `enrich`.
* src/core/src/zava_forward/core/demo_document_seed.py: baseline case stores EPC and Survey only; `repair-baseline`.
* src/core/tests/test_generated_dataset.py, test_demo_document_seed.py: new tests.
* src/core/README.md, docs/capstone/demo/baseline-fix-2026-12-03.md, docs/reference/log.md, research replay script.

## Validation (local)

* `test_generated_dataset`: 18 tests OK; `test_generator_coverage`, `test_generator_pipeline`, `test_generator_determinism_matrix`: 28 OK; `test_demo_document_seed`: 8 OK.
* `ruff check src tests` and `ruff format` clean for touched files; `mypy` in src/core reports 3 errors, all in telemetry.py and device_provision.py, none in touched files (pre-existing: missing opentelemetry stub in this environment).
* Not run: full src/core suite, src/api suite, hosted CI, any live mutation. No live action taken.

## Assumptions

Spec 2781 (`demo-baseline.md`) absent; baseline inferred from issue and runbook (see research note). Aadi Kapoor and Miguel Garcia are live roster names for PM-01 and RC-01; the generator keeps Helen Marsden and Daniel Hedley.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Generator/seed fix: Have/Need tags | Proven locally | checklist test on generated case and seeded store; live Have/Need not re-read |
| Helen Marsden status (owner, status, next action one person) | Proven locally for generator | `test_demo_baseline_case_is_pinned...`; live display as Aadi Kapoor depends on live roster, unproven here |
| Assessment not done | Proven locally under stated interpretation | no Attended Assessment, one Booked |
| Handoff overdue, unconfirmed | Proven locally | aware offer, due_at before as-of, test moves with as-of |
| test_generated_dataset.py extended | Proven | 2 new tests, 18 pass |
| docs/capstone/demo/baseline-fix-<date>.md before/after | Proven | baseline-fix-2026-12-03.md |
| ZF-2025-0031 matches baseline on live | Unproven | reset apply is run later by the coordinator; spec 2781 absent |
