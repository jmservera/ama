---
description: Implementation evidence for the indexed sensor witness correction
ms.date: 2026-11-30
---

# RPI Changes: SQL latency correction

## Metadata

* Task ID: `sql-latency`.
* Plan: [.copilot-tracking/plans/2026-11-30/sql-latency-plan.md](../../plans/2026-11-30/sql-latency-plan.md).
* Scope: full plan P01-T01 through P01-T03.

## Execution Status

Partial. P01-T01 and P01-T02 are complete; P01-T03 remains active for release
validation. No live migration or deployment has been performed.

## Completed Work

### Indexed witness retrieval and additive migration

* P01-T01.
* [src/core/src/zava_forward/core/sensor_consumer.py](../../../src/core/src/zava_forward/core/sensor_consumer.py)
  now shares the safe JSON sensor expression between lookup and index DDL.
  SQL Server uses a bounded computed index key with full equality retained;
  SQLite uses a partial expression index.
* Fresh configuration and `migrate_witness_index()` install the same index.
  The explicit migration does not configure controls or initialize the store.
  Unmigrated schemas still execute the lookup.
* No change to serialization, retained-history validation, consent or receipts.
* Real-driver insert/update, replay and corruption regressions passed.

### Selectivity and migration regression evidence

* P01-T02.
* Four focused tests in
  [src/core/tests/test_sensor_consumer.py](../../../src/core/tests/test_sensor_consumer.py)
  cover populated and repeated migration, old-schema reads, long identity
  collisions and indexed access among 2,000 unrelated histories.
* SQLite EXPLAIN shows the sensor index. Actual SQL Server runtime XML shows
  `Index Seek` using `ix_sensor_delivery_sensor`.
* Disposable SQL Server 2022 and the deployed image's Python 3.12/native driver
  passed all 58 consumer/live-envelope tests. No shared or Azure database was
  used by these destructive test fixtures.
* A separate 296,222-row synthetic local benchmark measured unindexed misses
  at 2291.666, 734.817 and 713.710 ms; indexed misses were 439.114, 1.326 and
  1.050 ms. These are local results with different cold/warm costs, not live
  Azure recovery evidence.

## Implementation-Time Plan Updates

### Owner-authorized main integration

* P01-T03: after #2636 advanced main, the user explicitly selected merging
  latest `origin/main` into this topic and continuing validation.
* This is ancestry reconciliation without rewriting history. It grants no
  push, deployment or live schema-migration permission.
* Completed at merge commit `d9f7846fe`; no source conflict or history rewrite.

### Owner-directed CI/CD validation instead of a full local run

* P01-T03 and NFR-003: the owner explicitly said not to run the full gate locally
  now and to rely on CI/CD. No full local gate had started.
* The plan keeps SQL's full-tier classification, retains targeted evidence and
  requires exact-head hosted status with any coverage gaps stated. This is an
  explicit local-gate deferral, not a successful full receipt.
* Push, live migration and deployment still need separate confirmation.
* The owner subsequently requested a PR, authorizing publication of this
  topic to origin for CI/CD. Live migration, deployment and merge remain
  unauthorized. A draft preserves the known validation/review holds.

## Business Alignment

* None; no departure from cited sensor evidence or SQL case authority.

## Validation Record

| Check | Status | Evidence or reason |
|---|---|---|
| Sensor family | Passed | 327 tests; 35 opt-in skips and 1 expected failure |
| Final consumer/live SQLite regression | Passed | 58 tests, Python 3.12 |
| Real SQL Server query plan and write regression | Passed | 58 tests, disposable SQL Server 2022, native mssql-python |
| Ruff and format | Passed | Both modified Python files |
| Bare core mypy | Failed | Pre-existing device_provision.py unused-ignore; new source/tests have no remaining findings |
| Full local gate | Skipped | Explicit owner instruction: do not run locally now; rely on CI/CD. Never started |
| Live query improvement | Passed | Live miss 0.0088-0.0386s (was 8.249s); receiver-window SQL CPU 4.0-9.75% (was 83.75-89.5%) |
| Hosted CI/CD | In progress | PR #2638 updated with updatable-ledger fix and 4-worker parallel `mssql` runner |
| Independent exact-head approval | Not run | Required before merge readiness |

## Pre-Review Reconciliation

Not ready; implementation and focused validation remain.

## Blockers

The host initially lacked Python 3.12 and libltdl. An isolated runtime and native
library were restored from the cached application image without system changes;
pip restored declared tools after the missing-tool failure.

Bare core mypy fails on a pre-existing unused-ignore in
`src/core/src/zava_forward/core/synthetic/device_provision.py`. It remains
outside this correction. Full-tier and independent exact-head evidence remain
required except for the explicitly deferred full local run; no live changes or
remote push are authorized.

After fetching, `origin/main` advanced from `b360453d5` to `b39c7e5ca`
(#2636, simulator cache sizing). None of this correction's source or tests,
the baseline type-error file or the gate changed in that commit.
`clean_identity()` requires the current main base as an ancestor; the gate
cannot honestly run against this topic until ancestry is reconciled. The owner authorized and completed a non-rewriting main integration.

## Remaining Work

P01-T03 release validation, followed by eligible Review and any authorized
live migration. Draft [PR #2638](https://github.com/jmservera/ama/pull/2638)
is published against main at `ce0036e1f`. GitHub CLI GraphQL creation failed
with a rate limit; REST lookup confirmed no PR existed and REST creation
succeeded. Documentation is written but live speedup is unproven.

## Follow-Up Items

Table/Blob telemetry separation and a verified history checkpoint protocol are
deferred beyond the selected immediate correction.
