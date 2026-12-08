---
title: Issue 2783 demo baseline reset, live re-proof and timeout hardening
description: Per-criterion re-proof of scripts/demo/reset_demo_baseline.py and make demo-reset on the demo deployment, 8 December 2026
ms.date: 2026-12-08
---

Refs #2783 (spec #2781; wow tile #2785 still open). Synthetic demo only, desktop, resource group `ama`, app `ca-cutover-test-demo-api` (one Running revision at 100 percent traffic). Run 2026-12-08 about 01:19 to 02:00 UTC with a 0600 session cookie from `scripts/demo/demo_session.py` (credentials read at runtime, never printed). Builds on the [2026-12-04 note](./2026-12-04-issue-2783-demo-baseline-reset-live.md). No Azure resource was created or changed.

## Runs

| Run | Outcome |
| --- | --- |
| `make demo-reset` (dry run) | Exit 1. All findings ok except ZF-2025-0030 sensor readings `ok/stale` (manual) and consent expiry `manual` (control expiry lives in SQL) |
| `az containerapp job execution list` (read only) | `job-live-simulator` ran every 7 to 8 minutes and `job-live-receiver` every 30 minutes, all Succeeded; the stale reading was lag between receiver runs and no schedule was touched |
| Two `APPLY=1 ... --consent-expiry 2029-01-01` runs, old code | Both ended in an uncaught `TimeoutError` traceback: the fixed 90 s per-request limit was too short |
| Timings with the same cookie | `/api/cases/ZF-2025-0031` 117 s, `ZF-2025-0029` 148 s, `ZF-2025-0030` 41 s, `/api/me` 88 s, `/api/progress` 46 s, `/api/cases/.../sensors` 0.4 s |
| `make demo-reset ARGS="--timeout 1"`, fixed code | Exit 2, `refused: request failed (TimeoutError); no further writes`, no traceback |
| Two `APPLY=1` runs, fixed code | Each: `applied 0 action(s); 0 manual item(s)`; ZF-2025-0030 `ok/fresh`; expiry 2029-01-01 ok; read model `refreshed`; `before.json`, `after.json` and `report.md` written; a scan for cookie, password and `@` found none |

## Defect found and fixed

The script treated a slow API as a crash: a `TimeoutError` or `URLError` produced a traceback and, after writes, no report. It now converts transport errors into a clean refusal (exit 2), says to re-run to verify when that happens after writes, and takes `--timeout` (default 300 s, was a fixed 90 s). Test: `test_a_slow_api_stops_cleanly_instead_of_a_traceback`; the live `--timeout 1` run exercises the real transport path. The change is in `scripts/demo/`, not `src/`, so the focused tier applies.

## Unexplained observation

Authenticated reads on the demo API stalled for 40 to 150 s while the sensors route answered in 0.4 s and `/api/health` in 0.1 s. This lies outside the issue and was not diagnosed (no SQL or trace read). It is a panel risk, because a cold first click may take minutes. Recorded as a follow-up, not claimed fixed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Dry-run default | Proven | dry run wrote nothing; unit test |
| `--apply` and `--target demo` required | Proven | live apply exit 0; refusal covered by unit test and the 2026-12-04 live refusal |
| Refuse unless profile demo and rg `ama` | Proven | 2026-12-04 live refusals (`prod`, `other`) and unit tests; not re-run today |
| Allowlist abort | Proven (unit) | `test_allowlist_is_enforced_at_the_write_seam` |
| Snapshot `before.json` before writes | Proven | live apply wrote it |
| Idempotent | Proven live | two applies today, 0 actions each |
| No rollout in progress | Proven | single Running revision at 100 percent passed; the `ScaledToZero` fix held |
| Reject rehearsal artifacts via API, reason `demo reset` | Unit only | no ready proposals existed live |
| Expire rehearsal artifacts | Unproven | no staff API route; ledger history is never changed |
| Reset ZF-2025-0031 | Proven as state read | Design and Consent absent, owner and waiting on Aadi Kapoor, handoff Offered, 0 ready proposals; file and owner repair has no API (manual command printed) |
| Uncheck ZF-2025-0029 choices | Proven as state read | sensor choice `not granted`; no API to change it |
| Sensor consent mix | Proven as state read | 10 granted, 10 withheld |
| Consent expiry after 14 Dec | Partly proven | `--consent-expiry 2029-01-01` is the 2026-12-04 SQL read, not re-read today |
| `--prune-retry-events` | No-op by design | append-only ledger; unit test |
| Refresh wow read model | Unproven | `/api/progress` answers `refreshed`; the wow tile of #2785 is open |
| Check, `after.json`, `report.md` | Proven | live apply today |
| Case ids only in output | Proven | scan of outputs |
| `make demo-reset` | Proven | all live runs went through make |
| Time-dependent values relative to demo date | Proven | `--demo-date` defaults to 2026-12-14; the handoff check is relative to it (unit test) |

Throwaway resources: none. Nothing pushed.
