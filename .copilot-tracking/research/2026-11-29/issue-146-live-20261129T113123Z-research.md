---
title: Issue 146 research, run 20261129T113123Z
ms.date: 2026-11-29
---

Refs #146. Synthetic demo, resource group `ama`, read-only Azure queries.

## Findings

* Per-job metric alerts exist in source for orchestrator, ledger, import, rank and auth jobs; live receiver and simulator have their own (#2563). Live `az monitor metrics alert list -g ama` confirms job, IoT, poison, ledger and AI alerts enabled.
* `job-184-bodyscan` and about 40 other jobs in workspace `log-cutover-test` come from other resource groups, so a per-job metric alert cannot cover them; the job tile showed 4 failure events for bodyscan with no alert.
* Availability tile reads `AppAvailabilityResults`, 0 rows (no availability tests provisioned). Live `ContainerAppSystemLogs` for apps has `ProbeFailed` (8774 in 7 days), `ContainerStarted` (387), `ContainerTerminated` (37) rows, usable as a replica-health proxy, not an SLO.

## Gap and choice

* Add a workbook tile `app-replica-health` (per app: starts, probe failures, terminations) beside the empty availability tile.
* Add a scheduled-query alert on job failure events for jobs without a per-job alert, same candidate gates and owner role, runbook entry.

Planning Readiness: Ready.
