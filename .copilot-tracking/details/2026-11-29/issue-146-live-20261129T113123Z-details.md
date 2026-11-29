---
title: Issue 146 plan details, run 20261129T113123Z
ms.date: 2026-11-29
---

Rule query: `ContainerAppSystemLogs` rows with a nonempty `JobName` not in the covered list and with `Reason == "BackoffLimitExceeded"` or `Log has "has a failed container"`; Count greater than 0, PT15M window, severity 2, enabled only with the candidate gate.

Tile: per `ContainerAppName` (empty `JobName`), `Starts` (ContainerStarted), `ProbeFailures` (ProbeFailed), `Terminations` (ContainerTerminated); Insufficient when no rows.
