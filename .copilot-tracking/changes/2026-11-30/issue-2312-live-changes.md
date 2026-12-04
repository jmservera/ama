# Changes: issue #2312 (2026-11-30)

Tier: FULL classification (src code changed); the complete gate belongs to the coordinator and was not run (`rpi-checks.py --all` never run here). Focused checks run: unittest (6 OK), ruff check and format, mypy clean for new files.

## Files

* `src/core/src/zava_forward/core/eval_harness.py` (new)
* `src/core/evals/synthetic_eval_manifest.json` (new)
* `src/core/tests/test_eval_harness.py` (new)
* `src/core/README.md`, `docs/reference/README.md`, `docs/reference/log.md`, `docs/reference/research/issue-2312-eval-harness-2026-11-30.md`

No amendments or divergences from the plan.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Schema and synthetic example checked in, validated by test | Proven | `test_checked_in_example_is_valid`, `test_schema_rejects_bad_manifests` |
| Runner pass/fail per threshold and critical error, deterministic offline | Proven | `test_runner_is_deterministic_and_offline`, `test_reports_threshold_and_critical_failure` |
| Changing any frozen version invalidates result (test) | Proven | `test_changing_any_frozen_version_invalidates_result` |
| No live model call or approved threshold claimed | Proven for code; approval itself unproven by design (#108) | manifest validation forces `unapproved`; no network use |

Live Azure and Playwright proofs: not applicable (offline library, no deployed surface). Hosted CI unobserved.
