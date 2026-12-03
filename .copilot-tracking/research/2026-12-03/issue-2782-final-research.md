---
title: Issue 2782 final live cycle research
ms.date: 2026-12-03
---

Refs #2782. Synthetic demo only; revision `ca-cutover-test-demo-api--0000331` (100 percent, Healthy). Research disposition: executed. Planning Readiness: Ready.

## Findings (live, 2026-12-03 14:15 to 14:20 UTC)

| Brief item | Observed now | Conclusion |
| --- | --- | --- |
| 1 ZF-2025-0031 AI proposals | Check: 0 unreviewed proposals, PASS; reset dry run `ok` | Already cleared by the earlier live apply (issue-2782-live-apply note) and the check already counts only ready, unreviewed proposals; ledger history is not counted. No new write needed |
| 2 sensor cohort | Check: cohort 20, granted 10, declined 10, PASS. `COHORT_HOMES` in the check equals the 20 homes of `demo-baseline.md#sensor-cohort`. The reset dry run still says `not read (no --cohort-file)` | Check is correct. Reset needs `--cohort-file`; fix by defaulting to the spec list. Consent mix applied earlier through the audited store path and `demo_consent_mix.py merge-apply`; expiry (2026-12-21T12:50Z) is SQL-only and not re-read |
| 3 job-live-receiver Failed | Executions failed at 03:00, 07:00, 11:00, 12:30 and 14:00 UTC; the other 30 minute slots since 2026-12-02 08:30 Succeeded. Console log of the failed run: `Cannot run: SENSOR_WRITE_LOCK_BUSY`, exit code 2, 90 s after start | Transient contention on the shared write lock. The receiver (`live_receiver.main`) exits 2 on `ConsumerError` instead of retrying inside its 1500 s window. Holder not attributable (no SQL access here; no other app logged `lock busy`). Not the 2201 deadline defect (fixed, the run ends in 25 minutes when healthy). No source or Azure change made |
| 4 build commit unknown | Deployed API image `zava-forward-api:298956f74` has no baked commit; `tools/build_demo_images.py` and `src-deploy.yml` already pass `ZF_BUILD_COMMIT`. The resident app and live jobs log `build: commit=<sha>` | Recipe docs lack the instruction. Document it; a rebuild and redeploy is an Azure change outside this brief |
| extra | `job-live-simulator` digest `none` (job pins tag `demo-0e6bd31bdaf4`, not a digest); `ZF-2025-0030 fresh` stale since the 14:00 receiver failure | Out of scope; stale clears when the 14:30 receiver succeeds |

## Acceptance criteria (issue 2782)

Unticked criteria are the ones in the earlier changes record: consent expiry on or after 2026-12-21 (SQL only), `assistant_events` prune (append-only ledger), hosted CI (not pushed). Re-proof is in the changes record.

## Evidence pointers

* Check before: `/tmp/w2782/check0.txt` copied into `docs/reference/research/issue-2782-final-live-2026-12-03/`.
* Log Analytics queries (workspace `log-cutover-test`, `ContainerAppConsoleLogs`, `ContainerAppSystemLogs`), read-only.
