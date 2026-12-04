---
title: Issue 2782 final changes
ms.date: 2026-12-03
---

Refs #2782. Synthetic demo. Tier: focused (scripts and docs only; no `src` code change, so not FULL). No `rpi-checks.py` run.

## Changes

* `scripts/demo/reset_demo_baseline.py`: `spec_cohort()` reads the 20 homes from `docs/capstone/demo/demo-baseline.md` when `--cohort-file` is absent; granted now means any state other than `consent-withheld` (as in the check).
* `scripts/demo/test_reset_demo_baseline.py`: spec cohort test; granted-mix test uses stale and no-readings.
* `scripts/demo/README.md`, `src/api/README.md`: ZF_BUILD_COMMIT recipe.
* Report `docs/capstone/demo/baseline-cycle-2026-12-03.md`, research note and evidence, index, log.

## Live actions

Check, reset dry run, reset apply (0 actions applied; 3 manual items), check. Read-only `az` and Log Analytics. No roles, network, spend, telemetry or ledger change; no Azure resource created.

## Validation

`python3 -m unittest discover -s scripts/demo`: 24 pass. `ruff check` and `ruff format --isolated --line-length 100` clean on `scripts/demo`. Live check after: 31 PASS, 3 FAIL (job-live-simulator digest, receiver latest, build commit), 5 BLOCKED, 1 NOT RUN. Hosted CI not observed (not pushed).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| 0031 zero AI suggestions | Proven | Check PASS; ledger history not counted |
| Cohort 20, 10 granted and 10 declined | Proven | Check and reset read the spec cohort |
| Reset reads cohort without a file | Proven | Unit test and live dry run |
| Consent expiry on or after 2026-12-21 | Unproven here | SQL only; earlier SQL job reading cited |
| job-live-receiver latest Succeeded | Unproven | Diagnosed: lock busy and Event Hub connect faults; no fix deployed |
| Build commit shown | Unproven | Docs done; image rebuild and roll is an Azure change not made |
| assistant_events prune | Unproven | Append-only ledger |
| Report written | Proven | `docs/capstone/demo/baseline-cycle-2026-12-03.md` |
| Hosted CI | Unproven | Not pushed |
