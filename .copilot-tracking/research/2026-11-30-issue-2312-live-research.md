# Research: issue #2312 frozen evaluation harness (2026-11-30)

Research disposition: executed. Planning Readiness: Ready.

## Findings

* `src/core/src/zava_forward/core/heldout_eval.py` (#108) already freezes a large RAI held-out manifest tied to five assistants and six legacy families, with threshold approval stamps. It is coupled to the assistant registry and is heavy for a generic harness.
* `ai_eval.py` (#164) holds chat-specific freeze gates. Neither offers a small, generic manifest schema plus runner that reports pass/fail per threshold and per critical error, nor a result that is invalidated when a frozen version changes.
* Gap: a standalone `eval_harness.py` in `src/core` that depends only on the standard library.

## Design

* Manifest schema `eval-harness-manifest-v1`: `task`, `versions` (`task`, `model`, `prompt`, `policy`, `source`), `held_out_split` (case ids), `cases` (id, expected outcome, critical flag), `critical_errors` (id, description), `thresholds` (min_pass_rate, max_critical_errors), `approval_status` fixed to `unapproved`.
* `manifest_digest` covers frozen content; `validate_manifest` returns an error list.
* `run_evaluation(manifest, observed)` where `observed` maps case id to outcome: deterministic, offline, no network. The result records the manifest digest and the versions; `verify_result(result, manifest)` rejects a result when any frozen version or the digest differs.
* Never claims approved thresholds; `approval_status` must be `unapproved` and the report states approvals stay under #108.

## Acceptance criteria mapping

1. Schema and synthetic example checked in and validated by a test.
2. Runner pass/fail per threshold and critical error, deterministic offline.
3. Version change invalidates the recorded result (test).
4. No live model call or approved threshold claimed.

Live Azure and browser proofs do not apply: pure offline library, no deployed surface.
