---
title: Issue 2736 isolation reason changes
ms.date: 2026-12-03
---

Task 2736-isolation-reason. Tier FULL (src change; the coordinator runs the gate; `rpi-checks.py --all` not run).

## Changes

* `src/core/src/zava_forward/core/projection.py`: `_is_one_word_upload_reason` skips one-word alphabetic upload reasons of at most six letters at `documents.*.reason` and `document_history.*.reason` in `withheld_case_values` and `out_of_scope_values`.
* `src/core/tests/test_reference_grounding.py`: two regression tests (fail without the change).
* `docs/reference/research/issue-2736-isolation-reason-2026-12-03.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Validation

* Core: `test_reference_grounding` 42 OK; `test_chat_panel`, `test_live_report_withheld_scan`, `test_chat_isolation_single_model_route`, `test_handoff_card_list_visibility_2256`, `test_data_protection` 137 OK; `ruff check` clean; `mypy` 3 baseline errors unchanged; `ruff format` on `projection.py` already reported it unformatted before the change.
* Live read-only scan of 443 cases found the colliding value `review` (ZF-2025-0029, uploaded 07:37 UTC).

## Divergences

* A first source edit was made before the `implement-start` witness call; it was reverted at once, the changes record and witness were then recorded, and the edit was re-applied.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| What changed since 0000319 | Proven | Data (new upload reason) not gate code; git log, live scan |
| Colliding 6-char value identified | Proven | `review` on ZF-2025-0029 |
| Narrow fix, real cross-case leaks stay withheld | Proven locally | Tests: multi-word and 7-letter reasons stay `isolation-withheld` |
| Multi-agent question re-run live | Unproven | Needs deploy of this commit |
| SG items re-run live | Unproven | Needs deploy; pre-fix live result 0 of 6 |
| Throwaway resources deleted | Proven (none created) | Scan scripts live outside the repo |
