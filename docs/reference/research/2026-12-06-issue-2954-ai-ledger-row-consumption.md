---
title: Issue 2954 FAIL-4 AI ledger row consumption (research and evidence)
description: What consumes AI ledger rows on the synthetic demo, live evidence, per-criterion proof status and the budget guard
author: Copilot worker rpi-2954-live
ms.date: 2026-12-06
ms.topic: reference
---

Synthetic demo data only. No credentials, tokens or resident data are recorded here. Live reads were GET-only (one `/api/ai/meter` read after sign-in, plus Log Analytics queries). Nothing in Azure was changed and no live limit was touched.

## Question

Demo verification (2026-12-06 21:20 UTC) found 17,853 of 50,000 ledger rows left, against about 22,651 needed by the 2026-12-14 panel. Which writers spend rows, and is any of it waste?

## Method

* Code read: `src/core/src/zava_forward/core/ai_consumption.py` (`MAX_EVENTS = 50000`, `meter_use`, `reserve_in`, `dispatch_check`, `complete_in`, `_event`), `chat_demo_meter.py` (per-slot seeding) and `assistants.py` (`scan`, `claim`, `_execute_claimed`, `Limits.DEFAULTS`).
* Live meter read at 2026-12-06 23:45 UTC through the signed-in session: 32,552 rows, 17,448 left, no hold. Recent 3 h rows by kind: reserved 151, completed 149, output 128, alert 47. The rows used rose by 405 between the report (21:20 UTC) and this read.
* Live settings read with `az containerapp show` (non-secret keys only): `ZF_ASSIST_PROACTIVE=1`, `ZF_ASSIST_SCAN_INTERVAL=60`, `ZF_ASSIST_ACTIVE_CALLS=4`, `ZF_ASSIST_CALL_ALLOWANCE=1000000`.
* Log Analytics (`log-cutover-test`, table `ContainerAppConsoleLogs`): the ledger logs one `AI_LIMIT_BREACH reason=... route=workflow-only` line each time it appends an alert row.

## Findings

Rows per model call are fixed: one `reserved`, one `completed`, plus one `output` when a proposal is stored. Seeding adds one `price` and one `authority` row per capability per 15-minute slot that is actually used. These are intended and are what the panel needs.

The waste is the `alert` row. `_event` appends one alert row for every held attempt (`reserve_in`, `dispatch_check`, `complete_in`). The proactive scanner runs every 60 s over open cases and five capabilities, and every task is attempted up to twice. When the slot's budget cannot be trusted (an unsettled reservation older than 40 s makes every later attempt `liability-unknown`; an uncovered slot gives `authority-unknown` or `authority-expired`), each scanner task appends a new alert row for a hold that is already known.

Alert rows by day from the 30-day logs (one log line per row):

| Day (UTC) | Alert rows | Dominant reason |
|---|---|---|
| 2026-11-26 | 445 | authority-unknown |
| 2026-11-27 | 258 | authority-unknown |
| 2026-11-28 | 254 | authority-unknown |
| 2026-12-02 | 1,670 | authority-unknown |
| 2026-12-03 | 257 | liability-unknown |
| 2026-12-04 | 566 | liability-unknown |
| 2026-12-06 | 3,488 | liability-unknown (1,811 in 00-03 UTC, 1,398 in 15-18 UTC) |

About 7,500 alert rows in 30 days, one 1,666-row burst on 2 December, then bursts of 1,811 and 1,398 rows on 6 December; the 6 December rows alone equal 7 percent of the cap. Normal traffic (the observed 3 h window, 475 timed rows) spends about 160 rows an hour. Bursts, not the chat or briefing calls, are what a panel-week projection must guard against.

Other consumers checked and found proportionate: briefing calls triggered by page loads (about 33 calls in 3 h), chat (110 calls in 3 h), `read-document` (8).

## Fix chosen

A tested row budget guard in the ledger: cap alert rows per owner, reason and route to 25 in a 900 s window. The hold itself, the `DispatchHeld` result, the `AI_LIMIT_BREACH` log line and every financial check are unchanged, so no call is admitted that was held before. Only the append-only duplicate row is skipped, and a counter records how many were skipped. Limits (call, token, amount, 50,000 cap) are not changed.

## Acceptance criteria

Issue 2954 could not be fetched (`gh issue view 2954` returned "Could not resolve to an issue"), so the criteria below come from the task goal.

| Criterion | Status | Evidence |
|---|---|---|
| AC1 Identify what consumes ledger rows (background traffic, retries) | Proven | Code reading, live meter and the 30-day alert table above |
| AC2 Fix waste in code or add a tested budget guard, with a regression test | Proven in code (see the changes record for test output); not proven live because nothing is deployed (no push allowed) | Changes record |
| AC3 Live limits unchanged | Proven | No Azure write was made; the diff touches no limit constant |
| AC4 Rows suffice to 14 Dec | Unproven | Depends on deployment and on traffic; at about 160 rows an hour the 17,448 left last about 4.5 days, below the 8 days to the panel, so a code change alone does not guarantee it; raising or resetting the cap is an owner decision |

Planning Readiness: Ready.
