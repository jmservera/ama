# Changes r2: issue 2599 (Refs #2599)

Disclosure: the source edit was drafted during critique to test the design, before this record and the implement-start witness (the witness qualified it). Tier FULL (src changed): coordinator runs the gate; `rpi-checks.py --all` not run. No deploy, no Azure change.

## Files

* src/core/src/zava_forward/core/assistants.py: `listing()` on the lock-free read connection under `rel.read_only()`, repeating under `transaction()` only when a revocation was skipped; new `_listing`; `rai_metrics()` lock-free.
* src/core/src/zava_forward/core/assistant_release.py: `SKIPPED`, `read_only()` yields the skipped release ids.
* src/api/tests/test_assistants.py: three tests in `ListingReadsOnce` (fail without the change).
* docs/reference/research/issue-2599-listing-write-lock-live-2026-12-01.md, docs/reference/README.md, docs/reference/log.md.

## Validation

* 367 related tests OK (90 skipped): test_assistants, test_continuity, test_assistant_release, test_ai_consumption_api, test_map_sensors.
* mypy: src/api clean; src/core 3 pre-existing errors, identical without the change. ruff check clean on both modified core files.
* Not run: browser checks, hosted CI, deploy, MSSQL tests, `rpi-checks.py --all`.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code (no retry-event flood) | Proven in code and tests; worker storm proven stopped live (last `worker failed` 01:27:01Z); scan failures persist until this fix deploys | Research note; 59 s single `db.transaction` span; SQL firewall blocks event-kind breakdown (unproven) |
| rai-metrics clean 24 h metrics without weakening reconciliation | Unproven | Live `blocked`, persisted 16,307 > 10,000; cap and ledger untouched; expected to clear about 2026-12-02 01:30 UTC (arithmetic, unmeasured) |
| Proposals endpoint under 10 s live | Unproven (live 59 to 71 s on revision 0000271) | Needs deploy, not authorised here; time left after lock removal unknown |
| Agents standby explained or fixed | Proven (explained) | `ZF_AGENT_RESULT_ROUTE` unset live; designed default; owner decision to enable |
