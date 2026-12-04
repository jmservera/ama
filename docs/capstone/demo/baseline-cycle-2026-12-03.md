---
title: Demo baseline cycle, 3 December 2026
description: Live check, reset dry run, apply and re-check of the synthetic demo baseline on API revision 0000331 (issue 2782)
ms.date: 2026-12-03
---

Synthetic demo data only. Refs #2782. Resource group `ama`, profile `demo`, API revision `ca-cutover-test-demo-api--0000331` (100 percent, Healthy), resident app `ca-resident-demo--0000043`. Ids and counts only. Raw outputs: [issue-2782-final-live-2026-12-03](../../reference/research/issue-2782-final-live-2026-12-03.md).

## Result

| Run | UTC | Outcome |
| --- | --- | --- |
| Check before | 14:15 | 30 PASS, 4 FAIL, 5 BLOCKED, 1 NOT RUN |
| Reset dry run | 14:25 | Exit 1; only manual items (stale readings, consent expiry in SQL) |
| Reset apply | 14:27 | Applied 0 actions, 3 manual items left, exit 3; nothing was drifted that the API can change |
| Check after | 14:40 | 31 PASS, 3 FAIL, 5 BLOCKED, 1 NOT RUN |

## The four FAILs named for this cycle

| Item | State at the start | Outcome |
| --- | --- | --- |
| 1 ZF-2025-0031 shows 3 AI proposals | Already 0 unreviewed proposals (PASS). The earlier live apply cleared them and the check counts only ready, unreviewed proposals; disabled, failed and reviewed ledger rows are history and are not counted | Closed before this cycle; no write, no reject call needed |
| 2 sensor cohort reads 100 homes, 74 granted | Already reads the 20 homes of `demo-baseline.md` and finds 10 granted, 10 declined (PASS). The reset script did not read the mix without `--cohort-file`, and counted only `ok` as granted | Fixed: reset now defaults to the 20 homes of the spec and counts stale and no-readings homes as granted, as the check does; dry run reads 10 granted, 10 withheld. Consent expiry stays SQL-only (BLOCKED); the SQL job of the earlier apply read 2026-12-21T12:50Z at about 13:00 UTC and was not repeated |
| 3 `job-live-receiver` Failed | Failed at 03:00, 07:00, 11:00, 12:30, 14:00 and 14:30 UTC; the other 30 minute slots since 2026-12-02 08:30 Succeeded | Diagnosed, not fixed. See below |
| 4 build commit unknown | `ca-cutover-test-demo-api` runs `zava-forward-api:298956f74`, built without `ZF_BUILD_COMMIT`; the resident app and live jobs log their commit | Recipe documented in [scripts/demo/README.md](../../../scripts/demo/README.md) and `src/api/README.md`. Still FAIL until the API image is rebuilt and rolled, an Azure change this cycle does not make |

### job-live-receiver (issue 2201)

* The 2201 deadline defect is not the cause: healthy runs end after about 25 minutes with exit 0.
* Run 14:00: container log `Cannot run: SENSOR_WRITE_LOCK_BUSY`, exit code 2, 90 seconds after start. The same line appears for 03:07, 07:00 and 12:30. This is contention on the shared SQL write lock (the same signature as [issue 2601](../../reference/research/issue-2601-live-2026-12-01.md)). No other app logged `lock busy`, so the holder is not attributable without SQL access.
* Run 14:30: `Cannot run: IOT_RECEIVE_FAILED`, an Event Hub `ConnectError` on partition 1 at 14:32:31, exit 2. Three such lines in two hours, all from this job.
* `live_receiver.main` turns any `ConsumerError` or `StreamError` into exit 2 and does not retry inside its 1500 second window, so one transient fault fails the slot. Fix candidate (not done: it needs an image build, a registry window and a job update): retry lock-busy and connect faults with back-off inside the window.
* Effect on the demo: a failed slot only pauses new readings for 30 minutes. `ZF-2025-0030 fresh` was stale after the 14:00 failure and fresh again by 14:40. Rerun the check shortly before the panel.

## Still failing and why

| Check | Status | Reason |
| --- | --- | --- |
| `deployment job-live-simulator` digest | FAIL | The job pins tag `demo-0e6bd31bdaf4`, not a digest; changing it is an Azure write outside this goal |
| `job job-live-receiver` latest | FAIL | Latest slot failed on a transient Event Hub connect fault; the next slot is the retest |
| `build commit` | FAIL | See item 4 |

BLOCKED rows (no read path from here): load job has no executions, cohort and consent counts reader, consent expiry, AI summary permission (resident app), release expiry.

## Not touched

Roles, network, spend, model allowances, release limits, telemetry and ledger history. No Azure resource was created or changed.
