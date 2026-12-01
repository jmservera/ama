---
title: Issue 2599 proposals listing holds the write lock, live re-check and fix (2026-12-01)
description: Live measurements after the back-off fix reached the demo app, the lock-holding read found, its fix, and a per-criterion table of what is proven and unproven
ms.date: 2026-12-01
---

Scope: synthetic desktop demo, resource group `ama`, `ca-cutover-test-demo-api--0000271` (image `zava-forward-api:19914ab7b`, a descendant of the back-off fix `ad52420e82`; latest and latest ready both `0000271`). Probes ran as the Programme Manager test user in Playwright (Chromium), credentials read at runtime and never printed. Read-only: no Azure resource, setting or row was created, changed or deleted, and nothing was deployed. Refs #2599. Follows [the earlier 2026-12-01 note](./issue-2599-sql-write-lock-retry-storm-2026-12-01.md).

## Live observations (2026-12-01 02:33 to 02:40 UTC)

| Probe | Result |
| --- | --- |
| Console `worker failed` lines, 24 h | 516, last 01:27:01Z (the rollout); none since. The worker retry storm stopped once the fix was live |
| Console `scan failed ... sql-write-lock-busy`, 24 h | 124, still occurring at 02:29Z and 02:34Z while proposals reads ran |
| GET `/api/assistants/proposals`, five calls | 503 after 15.2 s, 503 after 15.4 s, then 200 after 71.1, 59.1 and 59.2 s; 866,260 bytes. Not under 10 s |
| App Insights for one 59 s call | a single `db.transaction` dependency of 59.0 s: the whole request ran inside one write-lock transaction |
| GET `/api/assistants/rai-metrics` | 200 in 0.68 s, `status: blocked`, `metrics: null`, `persisted: 16307` (18,444 earlier), over `MAX_CHECKPOINT` 10,000 |
| `#/ai-observability` | route renders; no 24 h metrics table |
| Direct SQL | refused by the server firewall; event-kind breakdown still unproven |

## Defect found

`Assistants.listing()` (the proposals GET) ran inside `transaction()`, which takes the application-wide `zavaforward_write` applock under SERIALIZABLE. A read of up to 50 tasks therefore held the exclusive lock for about a minute, which starves the scanner (`scan failed`), the briefing save and any other writer, and queues behind them (the 15 s 503s). The first fix bounded writers; this read was still a lock holder.

## Fix (local commit, not deployed)

* `listing()` reads on the lock-free `_read_connection()` under `rel.read_only()`. When a read finds a release that must be revoked, `read_only()` now reports the skipped release ids and `listing()` repeats once under the write transaction, so revocation and its audit event stay durable (the critique's blocking point).
* `rai_metrics()` is one SELECT and now uses the lock-free read connection.
* Unchanged: `MAX_CHECKPOINT`, audit reconciliation, append-only ledger, authorization (re-checked in every write action).
* Tests (`ListingReadsOnce`): no write lock on listing or metrics; repeat under the lock after a skipped revocation; read-only check reports the revocation. All three fail without the change. 367 related tests pass; mypy shows the same 3 pre-existing core errors with and without the change; ruff clean.
* Accepted limit: autocommit reads are a point-in-time view, so a scope or consent change landing mid-listing may show once more; not tested on live MSSQL.

## Per-criterion table

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven in code and tests; worker storm proven stopped live; scan failures remain until the lock-holder fix is deployed | Console counts above; 59 s `db.transaction` span; new tests. Event-kind breakdown unproven (SQL firewall) |
| rai-metrics returns clean 24 h metrics without weakening audit reconciliation | Unproven | Live still `blocked` with 16,307 persisted; clearing needs the old rows to leave the window (expected near 2026-12-02 01:30 UTC if no new flood, by arithmetic, not measured) and a deploy for the lock fix. No pruning, no cap change |
| Proposals endpoint under 10 s live | Unproven, disproven for revision 0000271 | 59 to 71 s live; fix awaits a deploy this task may not do. Whether the remaining time after the lock removal is under 10 s is unknown |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset on `ca-cutover-test-demo-agents--0000012`; standby is the designed default in `worker.py`; enabling it is an owner decision |
