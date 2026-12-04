---
title: Issue 2783 demo baseline reset, live apply proof and idle-revision fix
description: Per-criterion proof of scripts/demo/reset_demo_baseline.py and make demo-reset on the demo deployment, 4 December 2026
ms.date: 2026-12-04
---

Refs #2783 (spec #2781 landed as `docs/capstone/demo/demo-baseline.md`; wow tile #2785 is still open). Synthetic demo only. Run 2026-12-04 about 06:50 to 07:00 UTC against `ca-cutover-test-demo-api` revision `0000332` in resource group `ama`, with a session cookie from `scripts/demo/demo_session.py` (credentials read at runtime, never printed). It supersedes the read-only note of [2026-12-03](./issue-2783-demo-baseline-reset-live-2026-12-03.md), whose drift has since been repaired.

## Runs

| Run | Command | Outcome |
| --- | --- | --- |
| Dry run | `make demo-reset` | Exit 1: every finding ok except consent expiry, which is `manual` because the control expiry lives in SQL |
| Apply 1 | `make demo-reset APPLY=1 ARGS="--consent-expiry 2029-01-01"` | Exit 0, 0 actions, 0 manual items, read model `refreshed` |
| Apply 2 | same | Exit 0, 0 actions (idempotent) |
| Refusals | profile `prod`, `--target prod`, resource group `other` | Exit 2 each, with the matching reason |
| After the fix | `make demo-reset` while the API was `ScaledToZero` | Report produced, no refusal |

The 2029-01-01 expiry is the SQL read recorded at 04:59 UTC on 4 December in [baseline-cycle-2026-12-04](../../capstone/demo/baseline-cycle-2026-12-04.md); this session did not re-read SQL. `before.json`, `after.json` and `report.md` held case ids, states and counts only; a scan for cookie, password and `@` found none.

## Defect found

The first dry run was refused with `rollout in progress: revision Healthy/Activating` and passed on retry, and a later `az containerapp revision list` showed `runningState` `ScaledToZero`. The guard accepted only `Running` and `RunningAtMaxScale`, so an idle demo (Container Apps scales to zero) would be refused as a rollout although none is under way. `ScaledToZero` is now accepted; `Activating` and other states are still refused. Test: `test_an_idle_scaled_to_zero_revision_is_not_a_rollout`. The fix is in `scripts/demo/`, not `src/`, so the focused tier applies. The pre-fix refusal for `ScaledToZero` is shown by the unit test only; the live app had already woken when the old code was re-run.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Dry-run default | Proven | live dry run wrote nothing; unit test |
| `--apply` writes | Proven (0 writes needed) | apply exit 0; the fake-API unit tests prove the reject write path |
| `--target demo` required | Proven | live refusal `--target demo is required` |
| Refuse unless `ZF_DEPLOYMENT_PROFILE=demo` and rg `ama` | Proven | live refusals for `prod` and `other` |
| Allowlist abort | Proven (unit) | `test_allowlist_is_enforced_at_the_write_seam` |
| `before.json` before writes | Proven | file written by live apply |
| Idempotent | Proven live | apply 1 and 2 each 0 actions |
| No rollout in progress | Proven, with the defect fixed | live guard refused `Activating`; unit tests |
| Reject rehearsal artifacts via API, reason `demo reset` | Proven in unit; not exercised live | no ready proposals existed to reject |
| Expire rehearsal artifacts | Unproven | no staff API route; ledger history is never changed |
| Reset ZF-2025-0031 | Proven as a state read | live: Design and Consent absent, owner and waiting on Aadi Kapoor, handoff Offered to Miguel Garcia, 0 ready proposals; the script cannot repair files or owner through the API (manual repair command printed) |
| Uncheck ZF-2025-0029 choices | Proven as a state read | sensor choice `not granted`; no API route to change it |
| Sensor consent mix | Proven as a state read | 10 granted, 10 withheld |
| Consent expiry after 14 Dec | Proven from the recorded SQL read | 2029-01-01; not re-read today |
| `--prune-retry-events` | Proven as a no-op | table is an append-only ledger; unit test |
| Refresh wow read model | Unproven | `/api/progress` answers `refreshed`, but the wow tile of #2785 is open |
| Run check, after.json, report.md | Proven | live apply wrote all three |
| Case ids only in logs | Proven | scan of outputs |
| `make demo-reset` | Proven | all live runs went through make |

Throwaway resources created: none. Nothing was pushed.
