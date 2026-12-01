# Changes r8

Tier: focused (documentation and evidence only; no `src/` change). `rpi-checks.py --all` not run. `sensor_consumer.py` untouched; no meter event field.

## Planned and made

* `docs/reference/research/issue-2599-live-remeasure-0000279-2026-12-01.md` and its evidence folder (probe script, JSON result, two screenshots).
* `docs/reference/README.md` index row; `docs/reference/log.md` entry.
* No source edit: the proposals endpoint is under 10 s on 0000279, so the fix branch of the goal did not trigger.

## Result

Six live calls 2.10 to 2.45 s (200, 50 tasks). Span table names `listing.views.visibility` (1.31 s of 1.91 s per listing) as the largest remaining cost; recorded as a follow-up, not fixed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Lock holder and retry storm diagnosed and fixed in code | Proven in code and earlier notes; 0000279 console not proven (no lines ingested) | Earlier #2650 and #2656 notes; 0000278 console zero |
| rai-metrics returns clean 24 h metrics | Unproven | Live `blocked`, persisted 13,664 over 10,000; needs rows to age out; no cap or prune change allowed |
| Proposals endpoint under 10 s live | Proven for 0000279 | Six of six calls 2.10 to 2.45 s; App Insights stages |
| Agents standby explained or fixed | Proven (explained) earlier | `ZF_AGENT_RESULT_ROUTE` unset; owner decision to enable |

## Process note

The live measurement and note write-up ran in Research, before the plan; the `implement-start` witness therefore qualified that documentation edits predated it. No source file was edited at any point.
