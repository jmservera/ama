---
title: Changes record for issue 2599
ms.date: 2026-11-30
---

## Changes

* `src/core/src/zava_forward/core/assistants.py`: `_enqueue_task` skips a repeat proactive `invocation` event (`_proactive_recorded`); `_worker` polls on `_read_connection`.
* `src/api/tests/test_assistants.py`: new `ScanInvocationEvents` (red without the fix, green with it); `WorkerFailureReporting` patches `_read_connection`.
* `docs/reference/research/issue-2599-retry-storm-live-2026-11-30.md`, index and log entries.

## Validation

* Tier FULL (src change); the complete gate is not run here (coordinator owns `rpi-checks.py --all`). Hosted CI was not observed.
* `src/api`: `test_assistants`, `test_quality_sensors`, `test_assistant_release`, `test_continuity_epoch_export` ran 538 tests, one failure (the worker log test patched `transaction`), fixed and rerun OK. `mypy` in `src/api` clean; ruff clean on `assistants.py`. `src/core` mypy shows 3 pre-existing errors (missing opentelemetry stubs, unused ignore in `device_provision.py`) outside the change.
* `src/core` full discover run hit a 1,700 s timeout without a result (not a pass); the changed module is exercised by the `src/api` tests above.
* Not run: docs/capstone runbook, speaker-script regeneration and `validation.json` updates; they depend on live verification that did not occur.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven locally, not live | Research note; red/green tests |
| rai-metrics returns clean 24 h metrics without weakening reconciliation | Unproven | No deploy (registry public access disabled) and the ledger needs 24 h to drain |
| Proposals endpoint under 10 s live | Unproven | No deploy, no post-fix timing |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` absent by design |

## Divergences

* Live deployment, runbook update and pitch regeneration were not possible; recorded as unproven rather than claimed.
