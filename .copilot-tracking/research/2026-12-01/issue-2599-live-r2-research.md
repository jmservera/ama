# Research r2: issue 2599 (Refs #2599)

Research disposition: executed (read-only live measurement, code reading). Planning readiness: Ready.

Prior pass r1 (2026-12-01) merged as #2650 (worker/scan back-off, requeue bound). Live app `ca-cutover-test-demo-api--0000271` (image 19914ab7b, a descendant of ad52420e82, latest = latest ready) carries it.

## Live evidence (2026-12-01 02:33 to 02:40 UTC, Programme Manager session, Playwright, desktop)

* `worker failed` console lines: 516 in 24 h, last 01:27:01Z (the rollout); none since. The worker storm stopped with the deploy.
* `scan failed ... cause=sql-write-lock-busy`: 124 in 24 h, still occurring (02:29:16Z, 02:34:40Z) while proposals GETs were running.
* GET /api/assistants/proposals x5: 503 (15.2 s), 503 (15.4 s), 200 in 71.1 s, 59.1 s, 59.2 s; body 866,260 bytes. App Insights shows one `db.transaction` span of 59.0 s for that request: the whole call is inside one write-lock transaction.
* GET /api/assistants/rai-metrics: 200 in 0.68 s, `status: blocked`, `metrics: null`, `persisted: 16307` (was 18444), still over MAX_CHECKPOINT 10000.
* #/ai-observability renders; the 24 h table is absent (screenshot kept outside the repo tree, summarised here).
* SQL direct access: refused by firewall (unchanged); event-kind breakdown unproven.

## Root cause found (defect)

`AssistantService.listing()` (the proposals GET) runs inside `transaction()` -> `_transaction()`, which takes the application-wide `zavaforward_write` applock under SERIALIZABLE. A read of up to 50 tasks (2 history queries per task plus per-case snapshots) therefore holds the exclusive lock for about a minute, blocks the scanner and the Today's briefing save (`record is busy`), and itself queues behind any writer (503 at about 15 s). `_read_connection()` already exists for lock-free reads, with `rel.read_only()` to suppress release-invalidation writes (precedent: `forecast`). `rai_metrics()` is a single SELECT but also takes the lock.

## Not provable now

* Deploy is not authorised in this task, so latency after the fix, and a clean 24 h rai-metrics, cannot be measured live.
* rai-metrics will stay blocked until the pre-01:27Z rows leave the 24 h window (expected near 2026-12-02 01:30 UTC if no further flood); not forced by pruning the append-only ledger or raising the cap.

## Standby

Unchanged from r1: `ZF_AGENT_RESULT_ROUTE` is unset on the agents app (revision 0000012 Running), so standby is the designed default.
