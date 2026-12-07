---
title: Issue 2739 live re-check, 2026-12-07
description: App Insights evidence on revision 0000370 for general agent traces and failed model calls, a ledger fix for calls stopped before the first request byte, and a per-criterion table
ms.date: 2026-12-07
---

Scope: synthetic demo, desktop only, live Azure authorised by the owner on 2026-11-18. Issue #2739 has no checklist and no comments; criteria C1 to C7 come from the [2026-12-03 note](./issue-2739-live-2026-12-03.md) and the [2026-12-04 note](./2026-12-04-issue-2739-live-recheck.md). No credentials appear here. Evidence is in [issue-2739-live-2026-12-07](./issue-2739-live-2026-12-07/): [app-insights-queries.txt](./issue-2739-live-2026-12-07/app-insights-queries.txt), [revisions.txt](./issue-2739-live-2026-12-07/revisions.txt), [hourly.txt](./issue-2739-live-2026-12-07/hourly.txt) (columns: cap, liability, lock, ok, 429 per six hours) and [cluster-onsets.txt](./issue-2739-live-2026-12-07/cluster-onsets.txt). Queries ran about 21:12 UTC on workspace `log-cutover-test`; the three-day window starts 2026-12-04 21:13 UTC.

## Findings

* General traces: 3621 `invoke_agent general` spans in three days (1 failed), the latest at 21:11 UTC. Q4 in the file errored (query parse), so conversation id, provider and model kind were not re-read here; they rest on the 2026-12-04 Q4.
* Active revision `ca-cutover-test-demo-api--0000370`, created 2026-12-07 11:43 UTC, healthy. Image digest only (`86bcafcc...`); the commit it was built from is not recorded in the revision.
* The 2026-12-04 settlement retry is deployed: `ProgrammingError:sql_write_lock_timeout` first appears at 22:39 UTC on 12-04 (126 chat spans). `ProgrammingError:sql_error` appears only twice, both before 21:51 on 12-04.
* The 429 path: 315 `http_429` spans; hold clusters do not start from them (cluster-onsets.txt).
* Holds persist: 3757 `liability-unknown` spans, the last at 2026-12-06 23:09 UTC, none since (traffic since 12-07 is light, about five chats an hour). Of 27 hold clusters (a gap over ten minutes), onsets were preceded within two minutes by a lock-timeout settlement (14, so the retry did not always succeed), by `DispatchWithdrawn:refused` or `fence-stalled` (4), by `DispatchHeld:authority-expired` together with a `sql_error` (1), by a decision-endpoint `rate-limited` only (3, an unmetered call, cause not proven) or by nothing visible (5; a reservation unsettled for 40 seconds fits, cause not proven).
* Defect: `Ai._request` settles every exception raised after the reservation as `provider-unavailable`, including `DispatchHeld` from the dispatch recheck and `DispatchWithdrawn` from the send fence. Both are raised before the first request byte (`ai_consumption.DispatchWithdrawn` docstring, `ai_transport.Window.first_byte`), yet the settlement carries no usage and is a held completion, so one withdrawn call holds the whole budget window as `liability-unknown`. Example: 2026-12-06 00:16:44 `refused`, then holds from 00:17:19 for about 2.5 hours.
* Fix (local only, not deployed): outcome `not-sent`, settled at zero like a 429, still subject to the 40 second age guard; timeouts and HTTP errors stay fail-closed. Tests: `test_ai_consumption` (new zero-settlement case) and `test_ai_dispatch_marker` (hold and withdrawal settle `not-sent`, an OS error stays `provider-unavailable`). 82 tests across the four consumption and dispatch suites pass; ruff passes; mypy shows the same three pre-existing errors. The lock-timeout clusters are not fixed here: whether a longer retry helps has no evidence.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| C1 General chats emit `invoke_agent general` | Proven | Q1: 3621 spans, latest 12-07 21:11 UTC |
| C2 Span carries conversation id, provider, model kind, tokens | Proven on 2026-12-04 evidence only | Q4 here errored; not re-read on revision 0000370 |
| C3 Recent failed model calls explained | Proven | Q2 and hold-cluster triggers; 126 lock-timeout and the no-trigger clusters remain partly explained |
| C4 Authority-unknown flood stopped | Proven | Two `authority-unknown` spans since 12-04, on 12-06 15:03 (a revision deploy window) |
| C5 A 429 does not hold the slot | Proven by sequence | 315 429s, no cluster onset follows one alone |
| C5b Settlement lost to a write-lock timeout does not hold the slot | Partly mitigated, still failing | Retry deployed; lock-timeout onsets persist |
| C5c Call stopped before the first byte does not hold the slot | Fixed locally, not deployed | New tests; no deployment authorised by this brief |
| C6 Foundry Monitor renders the general agent | Unproven | Needs an interactive portal session, not available to the CLI login |
| C7 Old untagged errors root-caused | Unproven | The producing revisions are gone; spans carry only content-free codes |
