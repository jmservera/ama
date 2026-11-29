---
title: Issue 1288 live r17 details
ms.date: 2026-11-29
---

## Phase 1

Poll `/api/assistants/proposals` for the five demo homes with the employee sign-in, tolerating HTTP 503 from SQL write-lock contention. Success is a task with `dispatch.trigger` `proactive`, state `ready`, model attestation `matched`, and a `review_flag`. Capture case and sensor panel screenshots only when the panel text holds no e-mail address.

## Phase 2

`src/core/src/zava_forward/core/assistants.py`: split `_output_violates_visibility` into `_output_violation` (returns `forbidden-term`, `withheld-case-value`, `regulatory-guard` or `None`) and a boolean wrapper; set `role_withheld_reason` beside `role_withheld`; add the key to `TRANSIENT_VIEW_KEYS`. Test in `src/api/tests/test_assistants.py` (`OutputWithholdRule`). Validation: that test class, `test_assistants` module, `ruff check`, `mypy` in `src/core` and `src/api`.

## Phase 3

Remove the nine env vars; verify `/healthz`; write `docs/reference/research/issue-1288-live-r17-quality-sensor-evidence-2026-11-29.md`, index and log entries.
