---
title: Pause and start the synthetic demo
description: Coordinate SQL capacity, Container Apps and IoT simulator jobs
ms.date: 2026-12-11
---

Run from the repository root with Python 3 and Azure CLI after `az login`.
The script targets only resource group `ama` in the selected subscription.
Coordinate with other operators before applying changes; the preflight shows
recent activity and rejects incomplete app rollouts, but is not a distributed lock.

```bash
python3 tools/demo-lifecycle.py status
python3 tools/demo-lifecycle.py pause
python3 tools/demo-lifecycle.py pause --apply
python3 tools/demo-lifecycle.py start
python3 tools/demo-lifecycle.py start --apply
```

`status` prints SQL capacity and its restore target, app state and replica counts,
and IoT job schedules and running execution counts. It does not change resources.

Without `--apply`, pause and start only read Azure and print the planned commands.
Use `--subscription <id>` to select a subscription explicitly. `--timeout 3600`
sets each convergence wait (one hour by default). Existing SQL tier changes finish
before the script continues; progress is printed every 30 seconds while waiting.
SQL changes can take several minutes. Increase the timeout if Azure needs longer.

Transient read failures, including ARM 503 responses that Azure CLI reports as
HTML/JSON parsing errors, are retried up to four times with 5, 10, 20 and 40-second
delays. Read commands have a two-minute limit per attempt; write commands have a
30-minute limit and are not automatically repeated. While polling a confirmed
SQL tier change, a temporary `ResourceNotFound` also receives these bounded
retries; an initial missing database fails immediately. Permanent errors still stop
the operation. After an interrupted pause or start, repeat the same command:
saved SQL capacity and parked job schedules are retained.
Tag updates can take time to appear in Azure reads. The script waits for saved
or removed restore tags to become visible rather than failing on a stale read.

| Resource | Pause | Start |
| --- | --- | --- |
| SQL `sql-cutover-test-rzsrg/retrofit` | Save original objective in an Azure tag; change to S0, 10 DTUs | Restore saved objective before starting workloads |
| `ca-cutover-test-demo-api` | Deactivate all revisions | Exactly two replicas, min/max 2 |
| `ca-resident-demo` | Deactivate all revisions | Exactly one replica, min/max 1 |
| `ca-cutover-test-demo-agents` | Deactivate all revisions | Leave inactive |
| `job-live-simulator` and `job-live-receiver` | Save and park schedules; stop running executions | Restore schedules; start receiver before simulator unless already running |

S0 is the lowest Standard DTU tier. The database had a 30 GiB maximum and S3
(100 DTUs) when inspected on 11 December 2026. Basic supports only 2 GB; this
script does not shrink storage or change purchasing model. It refuses pooled,
non-Standard or oversized databases. The logical SQL server is not stopped.
The [Azure SQL DTU limits](https://learn.microsoft.com/en-us/azure/azure-sql/database/resource-limits-dtu-single-databases?view=azuresql)
describe these limits.

Deactivating revisions prevents HTTP and queue autoscalers from waking apps;
setting only minimum replicas to zero would not. Apps cannot serve requests
while paused. Start activates the current app configuration and can create a
revision to set the required replica limits; it does not deploy an image.
Scale updates can activate their new revision automatically. The script checks
the current revision state and activates only when needed, so a partially
completed start can be repeated.

Original SQL capacity is stored remotely as `zf-demo-original-sql-objective`
on the database, so it survives loss of this machine. Repeat pauses preserve it.
A successful start removes it; a start without that tag leaves current SQL
capacity unchanged and prints that choice. Schedules use the existing
`zf-paused-cron` job tags shared with `demo-simulator.sh`.

Failures exit nonzero and can leave a partly paused or started demo. Fix the
reported cause and repeat the same command; do not remove restore tags or
redeploy over a concurrent operator's changes. No automatic rollback runs.
If restore tags are lost, recover the original objective or cron from retained
operational evidence before proceeding. The script refuses parked jobs without
saved schedules.

IoT Hub, storage, registry and other resources remain provisioned and may still
incur charges. This pauses the IoT simulator and receiver, not IoT Hub billing.
Use this script rather than the older all-app `demo-scale.sh min` command when
you need agents to remain paused.
