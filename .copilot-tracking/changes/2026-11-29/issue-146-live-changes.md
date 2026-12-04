---
title: Issue 146 live changes (2026-11-29)
ms.date: 2026-11-29
---

Refs #146. Focused tier (no src change); `rpi-checks.py` not run. Hosted CI not observed (nothing pushed).

## Changes

* infra/monitoring-workbook.json: new `job-execution-health` tile (ContainerAppSystemLogs per job).
* infra/tests/test_monitoring_workbook.py: required columns and a no-data/not-ContainerTerminated test.
* infra/monitoring-runbooks.md: `job-execution-health` entry with owner role.
* docs/reference/research/issue-146-live11-job-health-2026-11-29.md, README index, log.

## Validation

* `python3 -m unittest discover -s tests -p "test_monitoring*.py"` (infra): 46 OK; `test_ai_obs*.py` OK; ruff format and check clean.
* Tile query executed live on `log-cutover-test`: 46 jobs, receiver 354/331/42.
* Divergence: the first column name `Completions` tripped the privacy regex test; renamed `CompletedRuns`.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Alerts cover job failures, poison queue, ledger digest, IoT | Unproven | Enabled in live10, two jobs uncovered, no firing or delivery (no drills) |
| Dashboard shows availability, errors, latency, cost vs budget | Partly proven | Queries execute; availability 0 rows, cost Unknown by design, no Portal render |
| Each alert has runbook entry with owner | Unproven | Proposed roles only; four legacy rules lack both; no named person |
| Tokenomics AI usage beside Azure cost, variance visible | Proven (demo) | Live10 execution, unchanged |
| Already ticked criteria | Not re-proven | Unchanged |
