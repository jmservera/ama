---
title: Research for issue 2599 (SQL write-lock retry storm, 24 h RAI metrics)
ms.date: 2026-11-30
task_id: issue-2599
---

* Research disposition: executed. Planning Readiness: Ready.

## Findings

* Live (Log Analytics, 2026-11-30): `Retrofit assistant worker failed ... cause=sql-write-lock-busy` appears on revisions 0000226, 0000229, 0000230 and 0000233 (25, 78, 8 and 30 hits in a 3 h window). The warning comes from `Assistants._worker` and is only the failed claim poll, not an event writer.
* Local reproduction (`Base` fixture, `epc=None`): each `scan()` re-enqueues the same 21 existing tasks and appends 21 `invocation` events (21, 42, 63, 84 over four scans, 21 tasks throughout). Cause: `_due` returns `exists is not None or not known`, so a known, still-eligible task is re-enqueued and `_enqueue_task` writes an `invocation` event every `scan_interval` (60 s). That matches the 18,444 rows in 24 h (about 12.8 per minute) and the `invocation` RAI metric inflation.
* Lock pressure: the worker idle poll (`SELECT ... assistant_tasks`) runs inside `transaction()`, which takes the exclusive `zavaforward_write` app lock (15 s timeout) every second per worker thread, and each scan writes under it per case.
* `rai_metrics.reconstruct` blocks when persisted ids exceed `MAX_CHECKPOINT` 10000; the ledger table is append-only, so existing rows cannot be removed and the 24 h window only clears 24 h after the flood stops.
* Agents standby: `zava_forward.agents.worker.main` prints the standby line unless `ZF_AGENT_RESULT_ROUTE=enabled`. The live app `ca-cutover-test-demo-agents` env list has no such variable (read with `az containerapp show`), and `infra/README.md` documents the Bicep omits it deliberately; with the flag but no API result route it exits fail-closed. Standby is intended and each new revision logs it once.
* Deploy: `crcutovertestrzsrg` has publicNetworkAccess Disabled (Premium, default Deny); `az acr repository show-tags` is refused, as in earlier passes. No live code deploy is possible without a network posture change outside the owner's decisions.
* Concurrent-deploy check before any change: latestRevisionName equals latestReadyRevisionName (`ca-cutover-test-demo-api--0000234`); no Azure mutation is made.

## Decision

Source fixes: (1) record a proactive `invocation` event for an existing task only once; (2) poll for runnable work on a lock-free read connection so idle workers stop contending for the write lock. `MAX_CHECKPOINT` and reconcile logic stay unchanged.
