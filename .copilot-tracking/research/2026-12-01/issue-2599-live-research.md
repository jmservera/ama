# Research: issue 2599 SQL write-lock retry storm (2026-12-01)

Disposition: executed. Planning Readiness: Ready.
Primary evidence: [docs/reference/research/issue-2599-sql-write-lock-retry-storm-2026-12-01.md](../../../docs/reference/research/issue-2599-sql-write-lock-retry-storm-2026-12-01.md).

* Worker and scanner retried at constant cadence; a no-progress claim re-took the write lock each second; a refused task was requeued by every scan with an append-only event each time.
* Live SQL row breakdown blocked by the firewall (not changed); live logs show worker failures 555 and scan failures 115 in 24 h.
* Agents standby is the designed default while `ZF_AGENT_RESULT_ROUTE` is unset.
* Out of scope: sensor_consumer.py, deploys, ledger pruning.
