---
title: Issue 2739 live re-check, 2026-12-04
description: App Insights evidence on the deployed image for general agent traces and failed model calls, with a per-criterion proven and unproven table
ms.date: 2026-12-04
---

Scope: synthetic demo, desktop only, live Azure authorised by the owner on 2026-11-18. Issue #2739 has no acceptance checklist and no comments; the criteria C1 to C7 come from [the 2026-12-03 note](./issue-2739-live-2026-12-03.md). No credentials appear here. Evidence is in [issue-2739-live-2026-12-04](./issue-2739-live-2026-12-04/): [app-insights-queries.txt](./issue-2739-live-2026-12-04/app-insights-queries.txt) (Q1 to Q5), [q6-sequence.txt](./issue-2739-live-2026-12-04/q6-sequence.txt), [q7-sql-error-chat.txt](./issue-2739-live-2026-12-04/q7-sql-error-chat.txt), [az-revision.txt](./issue-2739-live-2026-12-04/az-revision.txt) and [az-revisions-recent.txt](./issue-2739-live-2026-12-04/az-revisions-recent.txt). Queries ran about 21:35 UTC against workspace `log-cutover-test`.

## Findings

* General traces: 2545 `invoke_agent general` spans in two days (2 failed), the latest at 21:32 UTC, each with a `gen_ai.conversation.id` and provider `azure.ai.openai`. Model kind is `rule` or `none` when no model ran.
* Active revision `ca-cutover-test-demo-api--0000345`, image `185285d3a`, created 21:10 UTC, healthy. It contains the 429 zero-settlement fix.
* 429 fix: six 429 bursts since 14:45 UTC (14:45, 16:39, 17:36, 18:25, 20:58, 21:18) show no `DispatchHeld:liability-unknown` after them in Q6, unlike 2026-12-03 09:13 where 9 holds followed one 429. The 20:58 and 21:18 bursts fall across the deployment of 185285d3a, so the evidence is by sequence, not a controlled test.
* Two-day failure mix (Q2): 1804 `meter-capacity-reached` (16:49 on 12-03 to 10:49 on 12-04, the ledger row cap, separate from this issue), 312 `liability-unknown`, 282 `authority-unknown` (all before 22:50 on 12-02), 164 `rate-limited` decision fallback, 96 `http_429`, 41 `sql_error`, and small counts of authority-expired, refused, fence-stalled, one `http_500` and one timeout.
* Defect: the remaining `liability-unknown` holds follow `ProgrammingError:sql_error` chat spans, not 429s (Q6: 14:34 sql_error then holds 14:35 to 14:42; the same at 16:34, 17:21, 19:39, 20:13) or one `http_500` (18:54) and one timeout (20:41), which stay fail-closed by design. All 41 `sql_error` chat spans last 15 to 40 s and are raised at `mssqlstore.py` `_run`, matching the 15 s write-lock timeout (Q7). `Consumption._read` holds a reservation with no completion as `liability-unknown` after 40 s, so a settlement that loses the write lock leaves the whole budget window held.
* Fix (local only, not deployed): `Consumption.complete` retries once in a fresh transaction after a write-lock timeout, a late settlement is still held, other errors are not retried; the span reason is `sql_write_lock_timeout`. Tests: `test_ai_consumption` (three new) and `test_telemetry` (one new) pass. Two pre-existing `test_telemetry` errors (missing `opentelemetry.exporter` package) and three pre-existing mypy errors are identical without the change.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| C1 General chats emit `invoke_agent general` | Proven | Q1, Q4 |
| C2 Span carries conversation id, provider, model kind, tokens | Proven | Q4; tokens only when a model answered (Q4 sample was rule or none) |
| C3 Recent failed model calls explained | Proven | Q2 table and findings |
| C4 Authority-unknown flood stopped | Proven | None after 2026-12-02 22:50 UTC |
| C5 A 429 does not hold the slot | Proven on the deployed image by sequence | Q6; not a controlled test |
| C5b Settlement lost to a write-lock timeout does not hold the slot | Fixed locally, not deployed | Unit tests; needs an image build and redeploy, not done because this brief authorises no deployment |
| C6 Foundry Monitor renders the general agent | Unproven | The portal blade needs an interactive portal session; not available to the CLI login |
| C7 Old untagged errors root-caused | Unproven | Revisions that produced them are gone; spans carry only content-free codes |
