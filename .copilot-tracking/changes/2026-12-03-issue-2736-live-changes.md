---
title: Issue 2736 live changes
ms.date: 2026-12-03
---

Status: implemented, one review pass done. Not pushed; no PR. Refs #2736.

## Files changed

* `src/core/src/zava_forward/core/chat_panel.py`: (A) the post-call freshness re-query uses the same query as the pre-call bundle, so a general question with no reference match (for example "Hello") is no longer withheld as `scope-changed`; (B) `STATUS_CLAIM` no longer treats "complete details" as a status claim, and `unsupported_claims` accepts the question so a standard named in it (for example "PAS 2035") is not an unsupported figure. SG-003-shaped replies are answered.
* `src/core/tests/test_reference_grounding.py`: three regression tests (failed before the fix, pass after).

## Classification

Tier FULL (src change). This worker ran targeted local checks only; the coordinator owns the complete gate. `rpi-checks.py --all` was not run.

## Validation

* Targeted core tests (reference_grounding, chat_panel, chat_case_answers, chat_routing): 142 OK.
* Full `src/core` suite: 4596 run, 57 failures/errors, all in test_device_registry_azure, test_telemetry and test_discovery_assistant_demo; identical 57 with the change stashed (environmental, missing opentelemetry and Azure stubs).
* `src/api` chat, grounding and reference tests (576): OK, 1 skipped.
* ruff check and `ruff format --isolated --line-length 100 --check` on both files: clean.
* `python3 -m mypy` in `src/core`: 3 errors, all in telemetry.py and synthetic/device_provision.py; none in chat_panel.
* No web UI or `src/api/checks` files changed, so those extra gates do not apply.

## Per-criterion table

The issue has no tickable acceptance criteria; the goal items are listed instead.

| Item | Status | Evidence |
| --- | --- | --- |
| Root cause: no-match general question withheld as `scope-changed` | Proven | Stub regression test fails before, passes after; live logs show `chat-withheld skill=general` reasons |
| Root cause: SG-003 withheld on "PAS 2035" and "complete details" | Proven | Regression test; 3 of 3 live-model replays (gpt-4.1-nano, no case) reproduced the withhold before the fix |
| Failing regression test and fix | Proven | Three tests in `test_reference_grounding.py` |
| Grounding, read buttons, telemetry intact | Proven locally | 142 targeted core and 576 api tests pass |
| Live `isolation-withheld`, `reference-contract` and live `unsupported-status` causes on case ZF-2025-0122 | Unproven | Case data is in SQL and withheld text is not retained; local synthetic case answered 9 of 9 |
| Live SG-003 re-run after fix (expect above 1/6) | Unproven | Not deployed; pushing and deploying were forbidden |
