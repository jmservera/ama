---
title: Law chat latency, lock-wait instrumentation and read-first dispatch check (issue 2956, demo)
description: Follow-up to issue 2952 that times the write-lock wait and removes the exclusive-lock queue from the common model-call dispatch check, with a per-criterion table
ms.date: 2026-12-07
---

Synthetic demo data only. Issue 2956 does not exist on GitHub, so the criteria are derived from the task goal and the [2952 profile note](../../2026-12-06/issue-2952-law-chat-latency/README.md). Original RPI records are in [rpi/](./rpi/).

## Change

* `assistants.transaction` records the wait for the write lock on the `db.transaction` span as `zf.db.lock_wait_ms`.
* `Consumption.dispatch_check` decides on a lock-free read connection. With no hold it returns without taking the write lock; any hold repeats the unchanged locked check, which writes the alert and raises `DispatchHeld`. The read skips the shared row cache, which avoids the cache-lock inversion the 2952 critique found. Metering semantics are unchanged.

## Criteria

See the table in [the changes record](./rpi/2026-12-07-issue-2956-live-changes.md). C4 (under 10 s live) is unproven: it needs a deploy, which the demo brief does not authorise.
