---
title: Issue 1288 live r17 changes
ms.date: 2026-11-29
---

Refs #1288. Tier: FULL (source change). Not pushed; local commit only.

## Source changes

* `src/core/src/zava_forward/core/assistants.py`
  * `_output_violation()` returns `forbidden-term`, `withheld-case-value`, `regulatory-guard` or `None`. It names the rule and never the matched text. `_output_violates_visibility` is now a boolean wrapper.
  * The proposal view adds `role_withheld_reason` beside `role_withheld`; the key is in `TRANSIENT_VIEW_KEYS`.
  * `_worker` and `_scanner` failure warnings log `exc`, `cause` (`sql-write-lock-busy` or `other`) and `sqlstate`.
* `src/api/tests/test_assistants.py`: new `OutputWithholdRule` (2 tests); `WorkerFailureReporting` asserts `exc=RuntimeError cause=other`.

## Validation run

* `test_assistants`: 174 tests OK, 71 skipped (no SQL Server).
* `ruff check` on both files: clean. `src/api` mypy: clean. `src/core` mypy: 3 pre-existing errors (opentelemetry imports, `device_provision.py:127`), none new.
* Not run: hosted CI, SQL-backed tests, browser harness, `rpi-checks.py --all`.

## Live changes

* `ca-cutover-test-demo-api`: nine walkthrough env vars set (revision 207, scan tuning 208), all removed (revision 209, `/healthz` 200). Evidence: `azure_set.txt`, `azure_revert.txt`.
* No throwaway resources. A pending requested task `8f3b068b` remains in the live demo DB. The live image does not carry the source changes.

## Per-criterion table (criteria 3 to 8; 1, 2, 9 already ticked)

| # | Criterion | Status | Basis and limit |
| --- | --- | --- | --- |
| 3 | Snapshot uses the same IDs as the UI | Partial | r16: 12 IDs sent, 10 in the sensors view. r17 screenshot shows 12 readings, but the correlation invoke never ran, so no exact match. |
| 4 | Proactive, durable, deduplicated, bounded | Unproven | A proactive task was enqueued for ZF-2025-0030 but went stale ("Permitted source changed") and was never dispatched; no proactive model call. Receiver SQL failures stopped new readings. |
| 5 | Finding, cited IDs, model, version, unapproved status visible | Partial | r16 showed model, release and `unapproved`; the finding text was role-withheld and the rule unrecorded. The source now names the rule, undeployed. |
| 6 | Explicit failure states | Proven live | Out-of-date alert, "Assistance unavailable ... timed out" with manual route; screenshots in the evidence dir. |
| 7 | Local engineering evidence | Proven locally only | Unit tests pass; SQL and browser tests skipped without prerequisites. |
| 8 | Finite live walkthrough, visible attributed flag | Unproven | `job-live-receiver` failed with `SENSOR_SQL_UNAVAILABLE` at 16:00Z and 16:30Z, readings went stale, the worker never ran the pending task, no autonomous flag appeared. |
