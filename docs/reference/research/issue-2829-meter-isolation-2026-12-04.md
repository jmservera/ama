---
title: Issue 2829 demo AI meter cause, headroom check and owner requests
description: What filled the demo AI meter, how background traffic was isolated, the new headroom check and the unapplied owner change requests
ms.date: 2026-12-04
---

## Summary

The rehearsal hold `meter-capacity-reached` came from the ledger row cap, not from a per-window call limit. The partition `task_id='ai-consumption'` held 10,278 rows at 11:49 UTC on 2026-12-04 and the cap is now 50,000 (raised from 10,000 by issue 2822), so 39,722 rows are left. Chat is limited to 1,000,000 calls per 15-minute UTC slot, a figure no traffic has come near.

Scope is the two sections the issue names: the employee chat AI limit and the Foundry traces. Other items in the rehearsal log (the Awaab's Law retrieval, the rules-fallback rewrite, the duplicate resident-decision line) were not attempted.

## Evidence

All evidence is in the [evidence folder](./issue-2829-meter-isolation-2026-12-04/). Synthetic demo only; read-only SQL aggregates from a throwaway Container Apps job (deleted afterwards), no row content.

| File | Content |
| --- | --- |
| [meter-ledger-aggregates-2026-12-04.txt](./issue-2829-meter-isolation-2026-12-04/meter-ledger-aggregates-2026-12-04.txt) | Row counts by kind, day, reason and capability |
| [demo-check-live-2026-12-04.txt](./issue-2829-meter-isolation-2026-12-04/demo-check-live-2026-12-04.txt) | Live run of `check_demo_baseline.py --skip-deployment` |
| [trace-CT-82ac2ffe51314e33-scrubbed-2026-12-04.json](./issue-2829-meter-isolation-2026-12-04/trace-CT-82ac2ffe51314e33-scrubbed-2026-12-04.json) | Fallback trace, message content removed |
| [owner-change-requests.md](./issue-2829-meter-isolation-2026-12-04/owner-change-requests.md) | Unapplied requests with approvers |

### What filled the meter

| Row kind | Rows | Share |
| --- | --- | --- |
| alert | 3,419 | 33 percent |
| reserved | 2,073 | 20 percent |
| completed | 2,065 | 20 percent |
| output | 1,852 | 18 percent |
| price and authority (slot seeds) | 863 | 8 percent |
| review | 6 | under 1 percent |

* Each model call writes three rows (reserved, completed, output); each new 15-minute slot seeds an authority and a price row per capability.
* Alerts are all `workflow-only`: authority-unknown 2,706, liability-unknown 512, call-budget-limit 184, authority-expired 14, request-call-limit 3.
* The alert flood was 1,671 rows on 2 December and 257 on 3 December (last at 16:00 UTC). There were 0 alerts on 4 December across 90 reserved calls, after the scanner-seeding fix of issues 2737 and 2743.
* Calls on 3 December: chat 541, briefing 185, funding-evidence 29, assessment-preparation 28, read-document 18, works-resident-coordination 12, stock-prioritisation 5, quality-evidence 3. Chat and briefing dominate, and much of that is test-driven; scanner-type calls are 2 to 4 percent.
* Run rate: about 1,900 rows in the last 24 hours and 2,862 on the worst day. Ten days to the panel need about 19,000 to 29,000 rows, so the headroom is enough but not large.

The ledger stores capability, root and the synthetic owner, not the signed-in principal, so traffic cannot be grouped by caller from the meter.

### Window rule

A slot is the UTC quarter hour (`minute // 15 * 15`), fixed to the clock, not 15 minutes from first use. Slots abut. Each capability has its own authority and budget per slot, so the allowance is not shared between tasks; only the partition row cap is shared.

### Foundry trace

Trace `CT-82ac2ffe51314e33` (11:28 UTC) was read from `log-cutover-test` `AppDependencies` with the owner account: `invoke_agent employee-assistant` 21.7 s, `invoke_agent quality-evidence` 20.9 s, one `chat` span of 4.62 s (2,608 input and 268 output tokens), 10 `reference.read` and 5 `db.transaction` spans. No Log Analytics Reader assignment is listed on `appi-cutover-test` or `log-cutover-test`.

## Change

* `GET /api/ai/meter` (manager only, read-only, no query parameters) returns this slot's calls left, ledger rows and capacity, any hold reason and the last 3 hours of rows by kind. It counts rows in SQL, so it still answers when the partition is over capacity. `/api/ai/report` takes about 22 s live, too slow for the check.
* `scripts/demo/check_demo_baseline.py` adds four required rows under AI:
  * window calls left at least 20;
  * ledger rows left at least 100 with no hold;
  * rows left cover the days to 14 December at 3,000 rows a day;
  * at most 10 alert rows in the last 3 hours. A 24-hour window was rejected because 196 alerts from the afternoon of 3 December would fail the check until about 17:00 on 4 December.
* The rows are BLOCKED, never passed, when the route is absent.
* Demo baseline and runbook describe the rule.

## Acceptance criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| Cause identified | Proven | Aggregates above; code path `Consumption._fetch` raising on rows over `MAX_EVENTS` |
| Background traffic isolated or capped | Proven for today, not enforced | 0 alerts on 4 December; scanner is 2 to 4 percent of calls; the pause is an unapplied owner request |
| Headroom check in demo-check, fails under 20 calls | Proven by unit tests; unproven live | `test_check_demo_baseline.py` (edge at 19 and 20); live run shows BLOCKED because the deployed api image predates the route |
| Change requests prepared, unapplied, approvers named | Proven | [owner-change-requests.md](./issue-2829-meter-isolation-2026-12-04/owner-change-requests.md); the presenter object id is a placeholder the owner must supply |
| Dated fallback trace stored | Proven | Scrubbed trace JSON in the evidence folder |

## Open items

* Deploy the new api image, then rerun `make demo-check`; the owner decides when.
* Apply or decline requests 1 and 2.
* Alert de-duplication needs a design decision and its own issue.
