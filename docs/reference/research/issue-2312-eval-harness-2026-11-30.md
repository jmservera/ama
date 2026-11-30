---
title: Issue 2312 frozen evaluation harness (2026-11-30)
description: Standalone frozen manifest schema, synthetic example and deterministic offline runner with a per-criterion proof table
ms.date: 2026-11-30
---

Refs #2312, #108, #223. Synthetic demo, desktop only, owner decisions of 2026-11-18. The harness is an offline library: no deployed surface, so no live Azure or browser proof applies.

## What was added

* `src/core/src/zava_forward/core/eval_harness.py`: manifest schema `eval-harness-manifest-v1`, `validate_manifest`, `manifest_digest`, `run_evaluation`, `verify_result`.
* `src/core/evals/synthetic_eval_manifest.json`: synthetic example (4 cases, one critical error, two thresholds).
* `src/core/tests/test_eval_harness.py`: 6 tests.

## Per-criterion status

| Criterion | Status | Evidence |
| --- | --- | --- |
| Manifest schema and synthetic example checked in and validated by a test | Proven | `test_checked_in_example_is_valid`, `test_schema_rejects_bad_manifests`; `PYTHONPATH=src:tests python3 -m unittest test_eval_harness` from `src/core`: 6 tests OK |
| Runner reports pass or fail per threshold and critical error, deterministic offline | Proven | `test_runner_is_deterministic_and_offline` (socket creation patched to fail; input order varied; identical results), `test_reports_threshold_and_critical_failure` |
| Changing any frozen version invalidates the recorded result (test) | Proven | `test_changing_any_frozen_version_invalidates_result` covers each of the five versions plus a threshold edit |
| No live model call or approved threshold claimed; approvals stay under #108 | Proven for the code | Runner takes supplied observations only; `approval_status` must be `unapproved` and is validated; result note defers to #108. Actual approval is not given here |

## Validation

* `ruff check` and `ruff format --isolated --line-length 100 --check` pass on the new files; `python3 -m mypy` in `src/core` reports no errors in them (six pre-existing errors elsewhere).
* The complete local gate was not run (coordinator-owned); hosted CI for the exact head is unobserved.
