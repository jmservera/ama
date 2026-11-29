---
title: Issue 146 live details (2026-11-29)
ms.date: 2026-11-29
---

Query: bare union source over `ContainerAppSystemLogs` filtered to non-empty `JobName`, summarised by `JobName` into `Starts`, `Completions`, `FailureEvents`, `LastEventUtc`, with `Status` of `Failures observed`, `No failures observed in window` or `Insufficient`. Owner and runbook columns link `infra/monitoring-runbooks.md#job-execution-health`. Failure events can exceed failed executions because one failed run emits both a pod and a backoff event; the tile says so.
