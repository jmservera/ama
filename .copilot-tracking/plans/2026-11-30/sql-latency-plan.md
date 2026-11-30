---
description: Indexed sensor witness lookup correction and evidence boundaries
ms.date: 2026-11-30
---

# RPI Plan: SQL latency correction

## Task Metadata

* Task ID and slug: `sql-latency`.
* Plan date: 2026-11-30.
* Plan path: `.copilot-tracking/plans/2026-11-30/sql-latency-plan.md`.

## Executive Summary

Make sensor witness retrieval seek by sensor instead of parsing the entire
delivery history for each incoming sample. The live empty lookup took
8.249 seconds against 296,222 deliveries. Preserve all existing admission and
payload-integrity checks. Add an explicit, additive migration for existing
databases and verify behavior and actual SQL access paths before any rollout.

Planning is complete and ready for implementation after a standard critique
with no findings. The user selected this narrow correction instead of moving
telemetry to a different service.

### What You May Not Know

An application deployment alone may not migrate an already configured sensor
store. The additive index must be installed explicitly. SQL changes require the
full validation tier. The owner now directs that the full local gate must not
run; hosted CI/CD is the remaining validation path. Focused local results are
not represented as a full receipt.

## Phase Checklist

This plan changes sensor witness lookup/schema support and its existing
regression tests; no component connections change.

<!-- rpi:phase id=P01 -->
### [ ] P01: Indexed witness retrieval without weaker evidence checks

Goals:
* Remove the measured cross-sensor scan while preserving retained history,
  consent, idempotency and fail-closed validation.

Dependencies:
* Completed research F1-F4 and confirmed D3.

Changes in the map: sensor witness query/schema support and regression evidence.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Index the witness lookup and support existing stores

Goals:
* Admission and chart witness reads can use a sensor-key index in SQLite and
  SQL Server; existing stores have a non-destructive migration path.

Requirements:
* FR-001, FR-002, NFR-001, NFR-002.
* Keep original JSON equality as a residual predicate if a bounded computed
  key could truncate a malformed value. Do not truncate authoritative data.

Details:
* Use one shared safe JSON expression for the index and query to preserve
  expression matching. SQL Server index keys must have bounded size.
* Fresh schema and explicit idempotent migration must install the same index.
  Migration must not configure controls, reseed cases or delete data.
* Keep old-schema query compatibility where the query can simply run slower
  before migration; report that migration is required rather than claiming
  rollout is complete.
* No changes to the global transaction lock or `_latest_observed` corruption
  checks are authorized.

References:
* [src/core/src/zava_forward/core/sensor_consumer.py](../../../src/core/src/zava_forward/core/sensor_consumer.py): `_schema`, `_witnesses`, `_latest_observed`.
* [docs/adrs/0003-journey-derived-capabilities-runtime-fit.md](../../../docs/adrs/0003-journey-derived-capabilities-runtime-fit.md): accepted-with-amendment Decision 6, BRD FR-048 and PRD FR-050; preserve idempotent sensor evidence and rejection routing.
* [.copilot-tracking/research/2026-11-30/sql-latency-research.md](../../research/2026-11-30/sql-latency-research.md): F3-F4, W5-W6.

Dependencies:
* None.

<!-- rpi:task id=P01-T02 -->
#### [x] P01-T02: Prove query selectivity and preserved sensor outcomes

Goals:
* Real SQLite and SQL Server evidence shows indexed retrieval, exact outcomes
  and safe repeated migration.

Requirements:
* FR-001, FR-002, NFR-001, NFR-002, NFR-003.

Details:
* Test ownership: extend existing `test_sensor_consumer.py`; maximum four new
  focused tests. No removals or generated test changes.
* Cover migration of an existing populated store, repeated migration, indexed
  access with unrelated histories, and a long-prefix JSON sensor value so an
  index cannot silently change exact-match behavior.
* Existing replay, corruption, malformed JSON, orphan witness, consent and
  live-schema suites remain the semantic regression evidence.
* Use a disposable local SQL Server database for SQL-specific DDL/index tests.
  Never point fixtures at Azure or a shared database.
* Use query plans and a fixed synthetic volume, not fragile CI wall-time
  thresholds alone. A later authorized live miss should be at least 10x faster
  and below 0.5 seconds under comparable conditions.

References:
* [src/core/tests/test_sensor_consumer.py](../../../src/core/tests/test_sensor_consumer.py): existing SQLite/SQL Server fixture.
* [src/core/tests/test_sensor_consumer_live.py](../../../src/core/tests/test_sensor_consumer_live.py): live-envelope integrity behavior.
* [src/README.md](../../../src/README.md): full local RPI gate.

Dependencies:
* P01-T01.

<!-- rpi:task id=P01-T03 -->
#### [ ] P01-T03: Record diagnosis, migration and exact validation status

Goals:
* Maintainers can reproduce the diagnosis, install the correction deliberately
  and distinguish source readiness from live improvement.

Requirements:
* FR-003, NFR-003.

Details:
* Update the existing core sensor documentation plus knowledge-base index and
  append-only log. Record actual measured latency and limits of attribution.
* Explain migration, verification, rollback without deleting history, and the
  deferred Table/Blob alternative.
* Preserve focused tests, ruff and bare core mypy results and independent
  exact-head review requirements. Commit dated original evidence; do not run
  the full local gate under the owner's later direction. Observe applicable
  hosted CI/CD on the exact published head and state any coverage gaps.
* Do not push or change the shared demo without explicit owner consent.

References:
* [src/core/README.md](../../../src/core/README.md): sensor processing documentation.
* [docs/reference/README.md](../../../docs/reference/README.md): knowledge-base index.
* [docs/reference/log.md](../../../docs/reference/log.md): append-only findings log.

Dependencies:
* P01-T02.

## User Decisions and Requirements

### Confirmed User Direction

* Investigate trace `77bc5ae1eb35f16cd5ac7904df37487f` and application-wide slowdown.
* Handle the task end to end.
* Implement indexed SQL correction now; keep storage separation as follow-up.

### Planning Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence | Impact |
|---|---|---|---|---|---|
| D3 | Indexed SQL correction, not storage migration | Confirmed | User | Intake follow-up selection | P01 scope |
| D4 | Full validation tier | Confirmed | Repository | SQL query/schema impact | Publication requires verified full receipt |
| D5 | Preserve full integrity semantics | Confirmed | Agent | Existing malformed/orphan witness tests | P01-T01/T02 cannot substitute an unchecked MAX |
| D6 | Do not run full gate locally now; rely on CI/CD | Confirmed | User | Later explicit instruction | P01-T03 uses hosted validation; no full local receipt is claimed |

## Planning Readiness and Next Step

| Field | Record |
|---|---|
| Planning execution and readiness | Complete; Ready |
| Decision participation | agent-owned, user-selected automatic session |
| Blockers | Pre-existing unused-ignore in device_provision.py; hosted CI and independent review remain. Owner-authorized main integration is complete |
| Latest critique | [.copilot-tracking/reviews/plans/2026-11-30/sql-latency-plan-critique.md](../../reviews/plans/2026-11-30/sql-latency-plan-critique.md), Complete / Pass |
| Relevant research | [.copilot-tracking/research/2026-11-30/sql-latency-research.md](../../research/2026-11-30/sql-latency-research.md) |
| Continuation owner | Automatic RPI Agent |
| Required gates or confirmations | Hosted CI/CD and independent exact-head review; owner explicitly deferred full local gate; live changes and push separately gated |
| Next action | Publish owner-requested PR and observe hosted CI/CD; full local gate explicitly deferred |

## Functional Requirements

* FR-001: Sensor witness queries use a sensor-key index without changing which
  exact JSON sensor and reading identities are accepted.
* FR-002: Fresh and existing stores receive the same additive idempotent index;
  migration preserves controls, receipts, readings and cases.
* FR-003: Documentation preserves the measured diagnosis, storage alternative,
  migration command and source-versus-live verification boundary.

## Non-Functional Requirements

* NFR-001: Actual query plans demonstrate indexed sensor selection rather than
  a whole-delivery-table scan on supported SQLite and SQL Server.
* NFR-002: Existing corruption, replay, consent, out-of-order and failure
  semantics remain unchanged; malformed payloads cannot break index creation.
* NFR-003: SQL impact remains full-tier, with the owner's explicit instruction
  not to run the full local gate now. Use exact-head hosted CI/CD evidence,
  disclose gaps, and retain separate publication and live-change confirmations.

## Risks and Open Questions

| Priority | Risk | Affected work | Control |
|---|---|---|---|
| High | Computed JSON column truncation changes equality | P01-T01/T02 | Residual full equality and long-prefix regression |
| High | SQL SET options are incompatible with indexed computed columns | P01-T01/T02 | Real-driver SQL Server DDL and subsequent insert/update tests |
| High | Live index build can block concurrent writers | P01-T03 | Explicit controlled migration window; no live changes yet |
| Medium | Local gate prerequisite unavailable | P01-T03 | Verify available isolated Python runtime; otherwise retain a publication blocker |

## Sources

* Research F1-F4 and W5-W8.
* Draft BRD and in-review unsigned PRD remain proposals; this correction follows
  the owner's explicit defect report and existing sensor contracts, not new
  business authority.
* [docs/adrs/0002-pilot-readiness-architecture.md](../../../docs/adrs/0002-pilot-readiness-architecture.md)
  remains Proposed, with separately accepted owner decisions. Decision 1
  retains SQL case authority.
* [docs/adrs/0003-journey-derived-capabilities-runtime-fit.md](../../../docs/adrs/0003-journey-derived-capabilities-runtime-fit.md)
  is Accepted with amendment. Decision 6 / BRD FR-048 / PRD FR-050 retains
  idempotent sensor evidence and rejection routing. This correction introduces
  no new approval, data lifecycle or autonomous action.

## Critique Disposition

* Setting: standard, session default.
* Status: Complete.
* Verdict: Pass; no findings in Coverage, Evidence, Executability or Risk.
* Scope lock: no test removals; at most four focused additions in the existing
  sensor consumer test file; no generated assets.

## Artifact Self-Check

Task IDs, source scope, measurable access-path requirements, existing semantic
regressions, migration safety, full-tier classification and publication
boundaries are recorded. Standard critique completed with Pass.

## Follow-Up Items

* Table Storage hot telemetry plus Blob raw archive is outside the owner-selected
  immediate fix. Preserve the research design for a separately approved migration.
* Sensor-local history validation still grows; replacing it requires an
  independently verified checkpoint/archival integrity protocol.

## Handoff

Implementation changes record:
`.copilot-tracking/changes/2026-11-30/sql-latency-changes.md`.
Continue automatically after the standard critique and any necessary corrections.
