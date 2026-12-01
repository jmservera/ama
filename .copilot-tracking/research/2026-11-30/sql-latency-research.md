---
description: Trace-led investigation of SQL latency and possible IoT contention
ms.date: 2026-11-30
ms.topic: reference
---

# Task Research: SQL latency investigation

| Field | Value |
|---|---|
| Date | 2026-11-30 |
| Researcher | RPI Agent |
| Output mode | convergence |

## Executive Summary

The supplied request took 100.923 seconds. Its five database spans took
4.229-7.972 seconds each and totalled 34.256 seconds. They represent complete
serialized transactions, not individual SQL statements. SQL CPU remained
81-92 percent in most minutes around the trace, while physical reads and log
writes were reported as zero percent at the metric's precision.

The exact IoT witness lookup took 8.249 seconds even for a nonexistent sensor,
compared with 0.021-0.053 seconds for indexed lookups on the same connection.
The database contains approximately 296,222 deliveries and 260,775 readings;
the delivery table has only its reference primary-key index. Every new accepted
sample repeats the JSON scan while holding the same global write lock used by
assistant and case work. This is a demonstrated source of delay, not merely an
assumption about IoT traffic.

Recommended immediate relief is an indexed sensor lookup without weakening
validation or removing history. A storage-first alternative is partitioned
Azure Table Storage for queryable telemetry plus Blob storage for raw history.
That changes recovery and cross-store consent consistency. The user selected
indexed SQL now and deferred storage separation.

## What You May Not Know

The tracing label hides a global transaction lock. Moving raw history to Blob
alone would not solve online chart queries or the remaining global-lock design.
The code dates to October/early November; accumulated data can expose this
problem without a recent query-code regression.

## Findings

### F1: The trace measures transactions, including connection and lock waits

The five `db.transaction` spans total 34.256 seconds within a 100.923-second
request. `Assistants.transaction` wraps connection creation, acquisition of
the application-wide exclusive write lock, SQL operations, commit and close.
Calling every span a slow individual query would misdiagnose the boundary.
The nested `chat` span also includes three of these transactions, so its
23.222 seconds cannot be treated as model-provider latency.

* Questions: Q1.
* Evidence state: evidence-backed finding.
* Evidence: W1 trace; C2 `Assistants.transaction`, `_transaction`; C3 `BEGIN`.
* Confidence: high; individual statement and lock durations are not instrumented.

### F2: The database is CPU-bound during the reported slowdown

The live database is Standard S3, 100 DTU, not the serverless default described
in older infrastructure documentation. CPU averages reach 81-92 percent through
most of 20:32-20:44 UTC. Physical read and log-write metrics report zero at
their precision; workers stay at 2-5 percent and sessions 0-1 percent.
This argues against an IO or connection-count ceiling.

* Questions: Q2, Q3.
* Evidence state: evidence-backed finding.
* Evidence: W2 ARM database configuration and exact-window Azure metrics.
* Confidence: high for the window; attribution to a statement is pending.

### F3: Ingestion rechecks history while holding the global write lock

For each new reading, `_quality` invokes `_latest_observed`. That loads every
retained reading for the sensor, plus witnesses selected by parsing
`sensor_delivery.observation_body` using `JSON_VALUE`. The delivery table
currently has only a reference primary key in the live schema, not a sensor
lookup index. This can make ingestion work increase with accumulated history.
Both ingestion and assistant transactions use `zavaforward_write`.

The live receiver runs for up to 1,500 seconds every 30 minutes. Its execution
started at 20:30, immediately before sustained SQL CPU rose at 20:31. This is
correlation. A bounded, read-only reproduction now measures that exact witness
query at 8.249 seconds for zero matching rows. Indexed reference and sensor
reading misses on the same connection take 0.053 and 0.021 seconds.
At 20:27-20:30, between receiver runs, SQL CPU averages only 1.25-1.5 percent;
it rises to 83.5 percent at 20:32 after the next receiver starts.

* Questions: Q2, Q3, Q4.
* Evidence state: evidence-backed finding for a material ingestion bottleneck.
* Evidence: C3, C4 sensor consumer; W2 metrics; W3 receiver configuration/executions;
  W5 live lookup measurements and index metadata.
* Confidence: high for the bottleneck and shared-lock mechanism. The API identity
  lacks VIEW DATABASE PERFORMANCE STATE and SHOWPLAN, so top CPU attribution,
  historical plans and individual live blocking chains were not available.
  No permission or network control was changed.

### F4: Growth explains why the same code becomes slower over time

The witness query's sensor filter is inside `JSON_VALUE`, with no supporting
index. Git blame dates the JSON lookup and complete-sensor-history validation
to 18 October, and the chunked reading-ID variant to 1 November. Live metadata
reports 296,222 deliveries and 260,775 readings at 20:50 UTC on 30 November.
Work per ingestion therefore depends on the growing entire delivery table,
in addition to the selected sensor's own history. Repeating that scan for each
sample amplifies CPU and lock occupancy.

* Questions: Q2, Q3.
* Evidence state: evidence-backed mechanism; historical latency curve unavailable.
* Evidence: C4, C5 git provenance; W5 current metadata.
* Confidence: high for growth dependence. No historical row-count series was
  recovered, so the exact onset date and growth slope remain unknown.

## Recommendation and Alternatives

An indexed sensor witness lookup is the smallest correction supported by the
live 8.249-second scan. Keep the existing payload digest, corruption detection,
idempotency, out-of-order rejection and consent controls. Do not remove the
global lock without independently replacing the authority/consistency it provides.

| Option | Benefits | Costs and risks | Disposition |
|---|---|---|---|
| Index sensor witness lookup in current SQL store | Directly removes the demonstrated cross-sensor scan; no data movement | Additive schema migration; selected sensor history still grows | User-selected immediate correction, D3 |
| Table Storage hot telemetry, Blob raw archive | Removes high-volume history from application SQL; sensor/time range queries | New private endpoint/RBAC/dependency, migration, replay and consent-consistency design | Deferred architecture alternative, D3 |
| Blob only | Cheap immutable bulk history and replay | No native sensor/time secondary index; naive file scans recreate the problem | Not recommended as the sole online query store |
| Increase SQL capacity | Can provide short-term headroom | Does not correct growing scan cost or writer serialization; recurring cost | Deferred |

For storage separation, use a sensor-plus-time-bucket partition and a time/reading
row key for hot queries, retaining current approval and consent authority in SQL.
Keep an immutable raw archive with explicit manifests/checksums and a rebuildable
serving projection. Markers must distinguish durable receipt from incomplete
projection; retries must be idempotent and uncertain outcomes must not acknowledge
success. Blob capture and a Table serving view require explicit retention,
private access and migration/cutover evidence, not an unconditional dual write.

## Scope and Questions

* Goal: explain the recent application slowdown and validate an effective fix.
* Audience: application owner and engineering maintainers.
* In scope: supplied trace, Azure monitor logs and metrics, SQL query and
  connection code, IoT ingestion, relevant configuration and recent changes.
* Out of scope: private datasets, unrelated cleanup, destructive SQL,
  unapproved deployment, scaling or billable load tests.
* Criteria: connect timings to a measured cause; distinguish database pressure
  from application overhead; preserve consent, data integrity and query behavior.
* Requested output: diagnosis, supported correction, focused regression evidence.

| ID | Question | Source | Status |
|---|---|---|---|
| Q1 | Where do the 6-7 seconds in the supplied trace occur? | User | Answered at transaction boundary; individual waits not available |
| Q2 | What changed and is SQL constrained, blocked or throttled? | User | CPU pressure and growth-dependent scan established; historical onset unknown |
| Q3 | Do IoT operations materially cause the slowdown? | User | Material bottleneck demonstrated; exclusive CPU attribution unavailable |
| Q4 | What correction or storage alternative preserves behavior? | User | Answered; indexed SQL selected in D3 |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence | Impact |
|---|---|---|---|---|---|
| D1 | End-to-end automatic progression | Confirmed | User | Intake form | Continue through validation and Review; retain safety confirmations |
| D2 | Read-only Azure diagnostics first | Confirmed | Agent | Causal evidence missing | No live changes during Research |
| D3 | Immediate indexed SQL correction; storage separation deferred | Confirmed | User | User selected indexed-sql; W5-W8 | Implement additive index/query correction without data movement |

### D3: Correction boundary

A: Add the indexed SQL correction now; defer storage separation.
B: Design Table/Blob separation before changing the serving path.

The user selected A. Storage separation remains
documented but is not part of this implementation. Live migration and remote
publication still require their separate confirmations.

## Risks and Open Questions

| Priority | Risk | Smallest evidence needed |
|---|---|---|
| High | Per-statement historical CPU/lock attribution is unavailable to the app identity | Optional separately authorized performance-state access; not required to reproduce the defective query |
| High | A migration or index build can briefly block a live shared database | Required validation and explicit live-change confirmation |
| Medium | Raw Blob archival alone does not provide low-latency online reads | Partitioned serving projection and recovery protocol |
| Medium | Sensor-local full integrity checks still grow with history | Preserve correctness now; design a verified checkpoint/archive boundary before bounding them |

## Planning Readiness and Next Step

| Field | Record |
|---|---|
| Execution | Complete |
| Research disposition | executed |
| Decision participation | agent-owned; automatic mode selected by user |
| Planning Readiness | Ready; D3 selects the indexed lookup correction |
| Research depth and helpers | Wider, Deeper and Contrarian complete; no helpers |
| Blockers | No implementation-planning blocker; optional performance-state diagnostics denied |
| Output mode and planning support | convergence; supports planning after evidence synthesis |
| Continuation owner | Automatic RPI Agent |
| Required confirmations | Live changes and remote push remain separately gated |
| Next action | Continue automatically into Plan for indexed SQL correction |
| Primary evidence file | .copilot-tracking/research/2026-11-30/sql-latency-research.md; date from user-supplied current date |

## Research Record

### Method and Boundaries

* Posture: balanced, default. The possible cross-workload regression makes
  adjacent connection, capacity and ingestion evidence relevant.
* Evidence root: .copilot-tracking; resolved before substantive search.
* Candidate areas: core SQL storage and telemetry, importer, monitoring runbooks,
  Azure Application Insights/Log Analytics, SQL metrics and query diagnostics.
* Prior knowledge: required case study, addendum, knowledge-base index and owner
  memory read. Earlier SQL warnings are leads only.
* Limits: research is read-only except its evidence and workflow state.
* Helper effort: auto; none used.

### Extensions and Participation

| Extension | Disposition | Scope |
|---|---|---|
| Repository instructions | Selected | Branches, evidence, validation and live safety |
| RPI research | Selected | Evidence-led three-wave research |
| Performance SLO planner | Skipped | Diagnosis, not new SLO/load-test design |
| DataOps | Selected | Preserve replay, idempotency, recovery and explicit admission boundaries |
| Troubleshoot | Skipped | Application issue, not Copilot session behavior |
| Owner intake | End-to-end | Agent-owned ordinary decisions; no exceptional-action consent |

### Research Cycle Log

#### Cycle 1

##### Wave 1: Wider

* Examined supplied trace, SQL capacity/metrics, deployed image, runtime logs,
  receiver scheduling and query implementation.
* Evidence: W1-W4, C1-C4. Runtime logs confirm 10-second case-list calls,
  a 41.7-second briefing and multiple health-check client disconnects.
* Reflection: prioritize CPU-consuming ingestion scans and global-lock waits;
  no evidence of an IO, worker or session ceiling.

##### Wave 2: Deeper

* Investigating statement costs, table/index sizes and connection timing.
* Direct VM SQL diagnostics failed because the installed driver cannot load
  and the database public network is disabled. Neither was modified.
* Existing private API Python console successfully opened a connection in
  0.658 seconds. A single active-request snapshot returned no other requests;
  visibility permissions and query-cache statistics remain to be checked.
* Reflection: a six-second token/connection delay is not established by the
  observed connection. Do not equate transaction spans with server execution.
* Live index metadata establishes only the reference primary key. Approximate
  row counts from `sys.partitions` avoid reading any payloads.
* The exact witness miss took 8.249 seconds; reference miss 0.053 seconds;
  sensor-reading miss 0.021 seconds. This isolates expensive query work from
  connection establishment on the same live connection.
* VIEW DATABASE PERFORMANCE STATE and SHOWPLAN are denied. A failed
  `dm_db_partition_stats` read was replaced with allowed `sys.partitions`
  metadata, not with a permission or firewall change.

##### Wave 3: Contrarian

* Challenged connection/token startup as the primary explanation: private
  connections opened in 0.536 and 0.658 seconds, and indexed lookups remained
  fast. This does not exclude occasional connection delays.
* Challenged IO/capacity saturation: low measured IO/log/worker/session
  utilization and fast indexed lookups argue against a generic slow SQL service.
* Challenged a recent-code-only regression: the defective query is older than
  the recent same-day fixes; its work increases with delivery-table size.
* Evaluated indexed JSON keys against Table Storage and Event Hubs Blob Capture
  using current Microsoft documentation (W6-W8).
* Reflection: fix the demonstrated scan before buying capacity or making a
  rushed cross-store migration. Storage separation remains a valid choice,
  but must preserve consent, failure recovery and current integrity checks.

##### Synthesis and Re-entry

| Material | Disposition | Rationale |
|---|---|---|
| Global JSON scan contributes to SQL/transaction delay | Accepted | Exact live query reproduction and shared-lock code |
| Every trace span is an individual SQL query | Rejected | Span wraps full transaction lifecycle |
| MSI or network alone explains the delay | Weakened | Subsecond connects and fast point lookups |
| All current CPU belongs to IoT | Unresolved | No performance-state permission; do not overclaim |
| Partitioned hot store plus raw Blob archive | Viable alternative | Appropriate key-based queries, larger consistency/migration scope |

Another full cycle is not required for the immediate diagnosis. Re-entry is
required if D3 selects storage separation, because its adapter and migration
contracts need additional evidence before planning implementation.

### Evidence Log

| ID | Claim or finding | Source or location | Retrieved and version |
|---|---|---|---|
| C1 | Earlier SQL lock/checkpoint warnings exist | docs/reference/README.md, How to Use This Knowledge Base | Local source, not a current measurement |
| C2 | Transaction span includes full serialized unit | src/core/src/zava_forward/core/assistants.py, `Assistants.transaction`, `_transaction` | Local source |
| C3 | Global writer serialization | src/core/src/zava_forward/core/mssqlstore.py, `BEGIN`, `_Conn` | Local source |
| C4 | New admission scans sensor witnesses and complete sensor history | src/core/src/zava_forward/core/sensor_consumer.py, `_write`, `_witnesses`, `_latest_observed`, `_schema` | Local source |
| W1 | Supplied trace timing | Azure Log Analytics workspace log-cutover-test, operation 77bc5ae1eb35f16cd5ac7904df37487f; https://learn.microsoft.com/azure/azure-monitor/logs/log-query-overview | Read 2026-11-30; 20:36:02-20:37:43 UTC |
| W2 | S3/100 DTU; CPU pressure, not measured IO pressure | Azure ARM and Monitor, retrofit database; https://learn.microsoft.com/azure/azure-sql/database/monitoring-sql-database-azure-monitor-reference | Read 2026-11-30; metrics 20:30-20:45 UTC |
| W3 | Receiver runs 25 minutes every half-hour | Azure ARM job-live-receiver configuration/executions | Read 2026-11-30 |
| W4 | Widespread slow HTTP calls and health disconnects | Live API console logs from revision 0000261 | Read 2026-11-30; bounded 20-line tail |
| C5 | Expensive JSON scan predates recent symptom report | Git blame of src/core/src/zava_forward/core/sensor_consumer.py `_witnesses` and `_latest_observed` | 18 October and 1 November source provenance |
| W5 | 296,222 deliveries, 260,775 readings; only reference index; witness miss 8.249s versus indexed misses 0.053/0.021s | Read-only private API console, sys.partitions/sys.indexes and exact parameterized lookups | 2026-11-30 around 20:50 UTC; no payloads returned |
| W6 | Computed JSON column plus B-tree index avoids repeated full scans; expression matching matters | [Index JSON data](https://learn.microsoft.com/en-us/sql/relational-databases/json/index-json-data?view=azuresqldb-current) | Retrieved 2026-11-30 |
| W7 | Table key point/range queries are efficient; table scans are not | [Table Storage query design](https://learn.microsoft.com/en-us/azure/storage/tables/table-storage-design-for-query) | Retrieved 2026-11-30 |
| W8 | Event Hubs Capture writes immutable Avro windows to Blob/ADLS; not an online sensor index | [Event Hubs Capture](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-capture-overview) | Retrieved 2026-11-30 |

### Artifact Self-Check

Reader-facing findings, alternatives, scope and limits are present. All three
waves and reflection are recorded. Measurements returned counts and timings,
not sensor payloads or credentials. Remaining gaps and D3 are explicit.
No application source, schema, live configuration or remote branch was changed.
