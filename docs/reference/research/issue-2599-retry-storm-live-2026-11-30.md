---
title: Issue 2599 assistant event flood and write-lock contention (live, 2026-11-30)
description: Diagnosis, source fix and per-criterion proof status for the demo retry storm
ms.date: 2026-11-30
---

## Evidence

* Read-only query inside `ca-cutover-test-demo-api` (revision 0000238 at the time, `az containerapp exec`, managed identity, SELECT only, no secrets printed): 18,626 `assistant_events` rows in the last 24 h. By kind: `invocation` 17,146 over 1,022 tasks, `disabled` 418, `completed` 319, `claimed` 255, `alert` 249, `reserved` 87, `output` 86, and smaller kinds. Task states: failed 1,008, ready 7, stale 5, disabled 141.
* So the flood is `invocation`, written by the proactive scan, not by the worker failure path. Log Analytics (`ContainerAppConsoleLogs`) shows the `sql-write-lock-busy` worker warning on revisions 0000226, 0000229, 0000230 and 0000233.
* Local reproduction with the assistants test fixture: four consecutive `scan()` calls leave 21 tasks and add 21 `invocation` events each (84 events).
* Cause in `_due`: `return exists is not None or not known` makes a known, still-eligible task re-enqueue every `scan_interval` (60 s); `_enqueue_task` then appended an `invocation` event each time. The worker idle poll also took the exclusive `zavaforward_write` application lock every second.
* Agents standby: `zava_forward.agents.worker.main` prints "standby, queue consumption is off" unless `ZF_AGENT_RESULT_ROUTE=enabled`. The live agents app has no such variable; `infra/README.md` records that the Bicep omits it so no queue message is consumed before an API result route exists. Each new revision logs the line once (revision 0000008 at 03:54Z, 0000009 at 08:55Z).
* Registry `crcutovertestrzsrg`: Premium, public network access Disabled, default Deny; tag listing is refused. No code deploy was possible, and none was attempted. `latestRevisionName` equalled `latestReadyRevisionName` before any read; the Azure estate was not changed.

## Source change

* `Assistants._enqueue_task` records a proactive `invocation` once per task; reactive requests, new tasks and requeues still record.
* `Assistants._worker` polls on a lock-free read connection; `claim()` re-checks under the lock.
* `MAX_CHECKPOINT`, the reconcile logic, and RAI, privacy, scan and approval controls are unchanged. The append-only ledger keeps the old rows, so the 24 h window drops below 10,000 only 24 h after a fixed image runs.

## Per-criterion status

| Criterion | Status | Basis |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven locally, not live | Diagnosis above; red then green regression tests in `src/api/tests/test_assistants.py` (`ScanInvocationEvents`). Not deployed |
| rai-metrics returns clean 24 h metrics without weakening reconciliation | Unproven | Needs a deployed image plus 24 h of drain; reconcile unchanged |
| Proposals endpoint under 10 s live | Unproven | Not deployed, so no post-fix timing; contention sources reduced in source only |
| Agents standby explained or fixed | Proven (explained) | Code and live env readback above; intentionally left in standby |
