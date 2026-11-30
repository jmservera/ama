---
title: Issue 146 research, run 20261129T195740Z
ms.date: 2026-11-29
---

Refs #146. Disposition: executed. Planning Readiness: Ready (provisional; findings appended below).

Prior passes (live10 to live12, PR #2567 merged) left three criteria unproven for want of a deployed rule, a named owner and a Portal render. The open follow-up is the unexplained ProbeFailed volume (8679 events in 7 days on `ca-cutover-test-demo-api`). This pass investigates it read-only, checks whether it is a real defect, and re-states per-criterion status.

## Findings (read-only, resource group `ama`, about 20:00 UTC 2026-11-29)

* `ca-cutover-test-demo-api` logged 8575 ProbeFailed events in 7 days over 326 replicas: Readiness timeout (3 s) 4432, Startup 2127, Liveness timeout (5 s) 1103, readiness summary 449. 4513 of them occurred more than 600 s after the replica's first log, so this is steady-state, not only start-up.
* Daily probe failures track database load: SQL `retrofit` (Standard S0) `dtu_consumption_percent` daily average 31.5 percent on 2026-11-22 (64 failures that day) rising to 66 to 73 percent from 2026-11-24, daily maximum 94 to 100 percent throughout.
* Cause in source: all three probes call `/healthz`, which runs `store.ready()`. `SqlStore.ready()` takes the process-wide `dblock` and runs a query, so the probe queues behind any request holding the lock and times out under database saturation.
* Consequence: the Liveness probe is database-dependent. 8 replicas were terminated with reason `ProbeFailure` in 7 days, restarting healthy processes when the shared database was slow. A liveness probe should test the process only; database readiness belongs to Readiness.
* Live drift (not a source defect): deployed Startup `failureThreshold` is 40; source is 80.
* No Easy Auth change needed: probes target the app port directly.
