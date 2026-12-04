---
title: Issue 2600 round 2 changes (2026-12-01)
ms.date: 2026-12-01
---

Tier: FULL (src change in `src/core`). Basis: touches the AI priority record in `store.py`; no permission, deployment, secret, dependency or gate change. `rpi-checks.py --all` was not run (coordinator runs gates). Hosted CI for the exact head is not observed (local commit, no push). No Azure mutation.

## Changes

* `src/core/src/zava_forward/core/ai_tasks.py`: `PRIORITY_FAILURE_CODES` maps validator errors to fixed codes.
* `src/core/src/zava_forward/core/store.py`: `Store.ai_priority` records a content-free `validation_failure` (`not_json`, `not_list_of_objects`, `unknown_or_duplicate_case`, `missing_reason`, `no_cited_items`, `critical_miss`, `withheld_value`, `forbidden_term`, `empty_output`) when the model was reached and its output rejected. No text is stored; validation rules and withholding are unchanged.
* `src/core/tests/test_priority_validation_failure.py`: four failure classes plus the workflow-only case.
* New note `docs/reference/research/issue-2600-live-round2-2026-12-01.md`, index and log entries.
* Evidence scripts: `.copilot-tracking/evidence/2026-12-01/issue-2600-live-r2/` (credentials read at runtime, structural output only).

## Validation

* New test 2 tests OK. Targeted core (priority order, resident decisions, data protection, owner override, consumption safety, coordinator, bounded AI invariants, cutover audit): 720 tests OK, 230 skipped (SQL). Targeted api AI tests: 159 OK. `mypy` in `src/api`: clean. `mypy` in `src/core`: 3 errors, all pre-existing (two missing OpenTelemetry stubs, one unused ignore in `synthetic/device_provision.py`), none in changed files. `ruff check` clean on changed files.
* Not completed: a full `src/core` discover run finished in 24 minutes but its pass/fail summary line was lost to output trimming and is not claimed; a full `src/api` discover run hit the 1700 s timeout. Hosted CI, the complete local gate and live re-verification of the new field (needs a deploy) did not run.

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Proven for dispatch; model text shown for 2 of 4 | funding_draft and read_document publish model text (earlier note); priority dispatched today (364 completion tokens, `invoke_agent priority` span) but its output is rejected; briefing withheld for the Programme Manager. Coordinator-role briefing unproven (no such session) |
| Role decision recorded | Proven | Programme Manager not added to `briefing` or `read_document`; notes and runbook row |
| Read with AI reaches the model | Proven | 237 tokens, `source: ai`, validated, `synthetic_safe` fixture (2026-12-01 post-deploy note) |
| Spans visible in appi-cutover-test | Proven | `AppDependencies` 1601 and `AppRequests` 552 in 30 minutes on revision `0000284`, content-free names |

Unproven: priority rejection class (new code not deployed); Coordinator, Grants and Quality session behaviour (no credential); hosted CI.
