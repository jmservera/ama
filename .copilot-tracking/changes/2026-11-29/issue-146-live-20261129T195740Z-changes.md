---
title: Issue 146 changes, run 20261129T195740Z
ms.date: 2026-11-29
---

Refs #146. Full tier (src change); `rpi-checks.py --all` was not run here, the coordinator runs the gate. Hosted CI not observed (nothing pushed). Nothing deployed; Azure calls read-only.

## Changes

* `src/api/src/zava_forward/api/server.py`: database-free `/livez`.
* `infra/modules/containerapps.bicep`: API Liveness probe path `/livez`.
* Tests: `src/api/tests/test_buildings.py` (new `/livez` versus `/healthz` test); `infra/tests/test_bicep_policy.py` and `test_container_contract.py` expect `/livez` for API Liveness.
* `infra/README.md`, `docs/reference/research/issue-146-live13-probe-failures-2026-11-29.md`, knowledge-base index and log.

## Validation

* `src/api` `test_buildings`: OK; `mypy` clean; `ruff check` clean on changed api files.
* infra `test_container_contract`, `test_container_hosting_completeness`, `test_bicep_policy`: 94 tests OK. `test_container_hosting_144` fails to import before and after (pre-existing). `ruff check` reports the same 6 pre-existing findings in the two test files before and after; `ruff format` clean.
* Divergence: none from the plan.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Alerts cover job failures, poison queue, ledger digest, IoT | Unproven | Rules for all four classes enabled live; job-failure-events rule not deployed; no firing or delivery (no drills) |
| Dashboard shows availability, errors, latency, cost vs budget | Partly proven | Queries execute; no availability tests; cost Unknown by design; no Portal render |
| Each alert has runbook entry with owner | Unproven | Owner roles only; no named person; four legacy live rules lack owners |
| Tokenomics: AI usage beside Azure cost, variance visible | Proven (demo) | live10, unchanged |
| Already ticked criteria | Not re-proven | Unchanged |
