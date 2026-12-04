---
title: Issue 2736 live verification of revision 0000320
description: Live check of the alert 503 fix as the test user, chat, briefing and span checks, the sibling GET write-lock fix and a per-criterion table
ms.date: 2026-12-03
---

Refs #2736. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime and never printed. No Azure resource was created or changed. Working record: [research](reports/2026-12-04/tracking-retirement/evidence/research/2026-12-03-issue-2736-live-verify8-research.md).

## Live result

Revision `ca-cutover-test-demo-api--0000320` (image `35a1ec080`, PR 2758) serves 100% of traffic. As the test user in Playwright, four case pages (ZF-2025-0122, 0148, 0001, 0010) were loaded twice each from 07:36 UTC.

* Every `GET /api/law/alerts?case=...` returned 200; no non-2xx response and no "Rule alert service unavailable" text. The panel's "Coverage: unknown" is its normal no-rules wording. ![Alerts panel](./2026-12-03-issue-2736-live-verify8/alerts-panel.png)
* App Insights (`log-cutover-test`) shows zero 5xx requests since 07:32:30Z.
* The safety question was answered on 0122 and 0148 ([screenshot](./2026-12-03-issue-2736-live-verify8/chat-safety.png)); Read saved document returned `GET /api/law/documents/...` 200 ([screenshot](./2026-12-03-issue-2736-live-verify8/read-saved.png)).
* `GET /api/briefing` returned 200 with sources ([screenshot](./2026-12-03-issue-2736-live-verify8/briefing.png)) but took 26 s, queued on the write lock.
* `invoke_agent` spans appeared for briefing, general, employee-assistant, quality-evidence, funding-evidence, gap-check, read-document and stock-prioritisation.
* The funding and quality multi-agent question was withheld on both cases in two runs ([screenshot](./2026-12-03-issue-2736-live-verify8/chat-multi.png)): one phrasing fails the typed reference contract, another trips the isolation citation gate (`match_len=6`, `document_history.n.reason`). Neither relates to the lock.

## Sibling angles

`GET /api/assistants`, `GET /api/assistants/simulation/quality` and the assistant detail route opened a write transaction and so waited up to 15 s on the `zavaforward_write` applock. They now read on their own connection and repeat under the lock only when a release revocation was skipped or a demo admission must be recorded, as `listing()` already did (`src/core/src/zava_forward/core/assistants.py`). Tests: `src/core/tests/test_assistants_get_no_write_lock.py` (one of two fails without the change); 281 api assistant tests and 45 related core tests pass apart from the pre-existing `test_demo_runs_from_this_worktree_without_inputs` failure, which also fails without the change.

The lock holder is the proactive scanner and workers: request-less `db.transaction` spans over the assistant tables run for 1.5 to 4 s back to back, once 17.7 s. The scanner writes the schedule inside its per-case transaction, so moving it out needs a redesign, not a tweak.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| PR 2758 merged, revision 0000320 live | Proven | Revision list, image tag |
| No alert 503 on case pages | Proven | 8 loads, all 200; zero 5xx in App Insights |
| No "Alert coverage unknown" message | Proven | Page text on every load |
| Chat safety question | Proven | Answered on two cases |
| Chat multi-agent question | Unproven, failing | Withheld; follow-up |
| My Cases briefing | Proven, slow | 200 in 26 s on the lock |
| Read saved document | Proven | 200 and reader opened |
| `invoke_agent` spans | Proven | Eight agents |
| Sibling GET write transactions | Fixed locally for assistants routes; briefing open; not live | Diff, tests; needs a deploy |
| Long lock holder | Partly proven | Scanner and workers; the 17.7 s span is not individually attributable |

## Follow-ups

* Deploy the next revision and repeat the registry and simulation timings.
* Move the `GET /api/briefing` audit, recommendation and staff writes off the request path.
* Diagnose the multi-agent reference-contract failure and the `match_len=6` collision.
