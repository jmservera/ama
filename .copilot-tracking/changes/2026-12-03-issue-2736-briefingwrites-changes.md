---
title: Issue 2736 briefing writes changes
ms.date: 2026-12-03
---

Tier: FULL (src code changes); the complete gate runs at the coordinator, `rpi-checks.py --all` is not run here.

## Changes

* `src/core/src/zava_forward/core/ai_tasks.py`: `finish` and `run_text_task` take `run_audit`; the `ai_run` audit is queued before `add_record` saves.
* `src/core/src/zava_forward/core/store.py`: `briefing` passes `run_audit=True` and no longer writes a separate audit transaction.
* `src/api/tests/test_assistant_release.py`: regression test for the write count.

## Validation

* `src/api`: `test_assistant_release`, `test_ai_tasks`, `test_ai_boundary` (197 tests, 16 skipped, OK). The new test fails without the core change (2 `BEGIN IMMEDIATE`) and passes with it (1).
* `src/core`: `test_task_contracts`, `test_epic104_bounded_ai_invariants`, `test_bounded_ai_gate_reasons`, `test_demo_release` (48 tests, OK).
* ruff check clean. mypy in `src/core`: 3 errors (missing opentelemetry stubs, one unused ignore), identical without my change.
* Audit ledger order for a briefing miss is now `ai_run` then `ai_record` (same transaction); text of both lines is unchanged. A financial-attribution hold adds a second `ai_run` line with the held outcome.

## Criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find SQL writes on the GET /api/briefing path | Proven | Research note: cache hit 0 writes; miss 3 write transactions (denial audit, record, `ai_run` audit) |
| Move or avoid them without changing content, prompt text or sources | Proven for the `ai_run` audit transaction | Diff touches no prompt or source code; briefing tests pass. The `ai_release_denied` audit (only while a release is missing) and the AI record remain, deliberately |
| Regression test | Proven | `test_briefing_miss_commits_record_and_run_audit_in_one_write_transaction` |
| Targeted core and api tests plus ruff green | Proven | Validation section; mypy errors pre-existing |
| Live test with the test user | Partly proven | Live cache-hit GETs return 200 in 65 to 82 ms (research note); the fix is not deployed (no push allowed), so the live write count is unproven |
