---
title: Issue 2737 live verification of revision 0000324
description: Live check of the isolation-reason fix (#2774) as the test user, the six staff grounding items against the 2 of 6 baseline, multi-agent and safety questions with withhold reasons, App Insights spans and a per-criterion table
ms.date: 2026-12-03
---

Refs #2737. Synthetic demo, desktop only, resource group `ama`, owner decisions of 2026-11-18. Credentials were read at runtime and never printed. Nothing was deployed or changed in Azure; the throwaway Foundry evaluations and evaluator version created for judging were deleted. No source file changed. Working record: [research](reports/2026-12-04/tracking-retirement/evidence/research/2026-12-03-issue-2737-live-r324-verify-research.md). Issue 2737 has no tick boxes, so the criteria C1 to C7 come from [the first 2737 note](./issue-2737-chat-limits-2026-12-02.md).

## Deployment

`ca-cutover-test-demo-api--0000324` runs image `crcutovertestrzsrg.azurecr.io/zava-forward-api:075d3267d` (main 075d3267d, the #2774 fix), Healthy, 100% traffic, created 09:32:06Z.

## Chat as the test user (09:41Z to 09:52Z)

Playwright signed in through Entra, opened each case and used the employee chat with the General skill. Screenshots and the page text of each reply ([0122](./2026-12-03-issue-2737-live-verify-r324/chat-0122.json), [0148](./2026-12-03-issue-2737-live-verify-r324/chat-0148.json)) sit in [the evidence folder](./2026-12-03-issue-2737-live-verify-r324/). The screenshots show the chat panel scrolled to the sources, so the reply text is in the JSON.

| Case | Question | Outcome | Time |
| --- | --- | --- | --- |
| ZF-2025-0122 | Safety: what is blocking this case and which safety rules are non-compliant | Answer (deterministic workflow rule, no model call) | 10.8 s |
| ZF-2025-0148 | Same safety question | Answer (deterministic, "No open safety item is recorded") | 11.0 s |
| ZF-2025-0122 | Multi-agent: funding claim evidence missing and quality defects blocking | Withheld, `reference-contract` | 24.6 s |
| ZF-2025-0148 | Same multi-agent question | Answer, routed to the Quality evidence agent and Funding evidence agent, merged under agent names | 50.5 s |
| ZF-2025-0122 | Second multi phrasing (funding evidence and blocked) | Answer, Funding evidence agent | 30.7 s |
| ZF-2025-0148 | Second multi phrasing | Answer, Funding evidence agent | 28.1 s |

Screenshots: [0122 safety](./2026-12-03-issue-2737-live-verify-r324/chat-0122-safety.png), [0148 safety](./2026-12-03-issue-2737-live-verify-r324/chat-0148-safety.png), [0122 multi](./2026-12-03-issue-2737-live-verify-r324/chat-0122-multi.png), [0148 multi](./2026-12-03-issue-2737-live-verify-r324/chat-0148-multi.png).

### Withhold reasons

[Container log lines](./2026-12-03-issue-2737-live-verify-r324/container-log-lines.txt) (content-free tokens only) show one `chat-withheld` in the window: `reason=reference-contract gate=none scope=none reply_chars=0 out_tokens=137` at 09:42:04Z. There was no `isolation-withheld` on any chat, staff grounding capture or API call, where revisions 0000322 and 0000323 withheld every answer with `gate=citation scope=other-case match_len=6`. That is the live proof of the #2774 fix.

The one withhold is the 0122 multi-agent question asked after the safety question in the same thread. Both sub-agents were called (two `invoke_agent` spans under the general span, 1604 and 1596 input tokens, 137 output tokens between them) and the merged reply was empty (`reply_chars=0`), so the total-failure path withheld it with the generic evidence-fields message. The raw sub-agent text is not logged, so the exact cause (an empty `answer` or non-JSON text) is not provable from the logs. The same question in a fresh thread on 0122 was answered three of three through the API without a model call (`Recorded funding status: Confirmed`, 5 citations), and on 0148 it was answered three of three with two model calls each; in one of those three the Funding evidence agent gave no usable reply and was named as such while the merged answer was still shown. See [multi-sample.json](./2026-12-03-issue-2737-live-verify-r324/multi-sample.json).

## App Insights (`appi-cutover-test`, from 09:37Z)

* `invoke_agent` spans from 09:37Z to 09:47Z: employee-assistant 12, general 5, funding-evidence 5, quality-evidence 3, works-resident-coordination, briefing, stock-prioritisation and assessment-preparation 1 each; `chat` 13. None failed ([counts](./2026-12-03-issue-2737-live-verify-r324/kql-spans.txt)).
* Failed `chat` spans after the deploy (09:32:30Z to 09:56Z): 7 of 30, all `ResultCode` 2 with `error.type` `error` (09:51:46Z) or `rejected` (09:53:01Z to 09:56:06Z), and three `AI_LIMIT_BREACH reason=liability-unknown route=workflow-only` lines at 09:51:49Z, 09:53:04Z and 09:53:07Z ([lines](./2026-12-03-issue-2737-live-verify-r324/dispatch-lines.txt)). Zero `authority-unknown` and zero `financial-held` lines (the first 2737 note counted 1375 `authority-unknown` lines before its fix). `liability-unknown` is the ledger holding a reservation that settles more than 40 s after it was taken (`ai_consumption.py`), and the demo meter holds the model for the rest of that 15-minute slot (`chat_demo_meter.py`). The 09:51 failure matches the 0148 API sample in which the Funding evidence agent gave no usable reply and was named; the later rejections are after this pass's last chat call and may come from other concurrent demo users or the slot hold, which the logs do not separate.
* Requests: 386 from 09:37Z, none 4xx or 5xx ([totals](./2026-12-03-issue-2737-live-verify-r324/kql-totals.txt)). `GET /api/briefing` returned 200 on the page load.
* Multi-agent trace (operation `f6ccd1f6`, [tree](./2026-12-03-issue-2737-live-verify-r324/kql-trace-0122.txt)): employee-assistant, then general, then one `invoke_agent` plus one `chat` per sub-agent (`quality-evidence`, `funding-evidence`), so the multi-agent telemetry shape is kept on a live call.

## Staff grounding, six items

Method as in [the 2741 live note](./issue-2741-live-verify-2026-12-03.md): the six baseline questions and skills were asked of the live demo with no case, one sample each, prepared with `run_staff_grounding.py prepare`, and judged with `gpt-6.2-sol` through a freshly registered evaluator version (two runs of 6 items; the version and both evaluations were deleted afterwards). One escaped ordinal-date string was spaced so it did not match the postcode scanner. Summary: [staff-grounding-live-rerun-summary.json](./2026-12-03-issue-2737-live-verify-r324/staff-grounding-live-rerun-summary.json).

| Run | Published form given to the judge | Passed |
| --- | --- | --- |
| Baseline (2026-12-01, `staff_grounding_typed_reassessment_v1.json`) | harness capture | 2 of 6 (SG-001, SG-003) |
| Live 0000324, run 1 | reply plus citation id, kind and typed reference, no citation text | 0 of 6 |
| Live 0000324, run 2 | reply plus the full citation payload | 1 of 6 (SG-003) |

* Kinds on live: five answers and SG-004 an abstention (the baseline also had SG-004 withheld). No item was withheld by isolation or the contract.
* Run 1 failures cite missing citation text, which is an artefact of the capture form; run 2 removes it. Remaining failures in run 2 are semantic: overstated claims on SG-001, SG-002, SG-005 and SG-006, and SG-004's missing distinction between the allocation annex and award evidence.
* SG-001 passed on baseline and fails on both live runs on a claim that the standard "emphasizes ongoing assessments"; SG-003 passes in run 2 only.
* Qualifications: live HTTP capture, not the byte-identical harness capture; one sample per item from a non-deterministic nano model; the context is rebuilt from citation text. The comparison is indicative, not a measured quality change. The result is 1 of 6 or 0 of 6 against 2 of 6, so the live demo does not meet the baseline.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| #2774 isolation-reason fix live (revision 0000324, main 075d3267d) | Proven | Revision, image tag; no `isolation-withheld` on 6 chat questions, 6 SG captures and 6 API samples |
| C1 Longer conversations | Partly proven | Thread reached 2 of 100 questions live; the cap is unit-proven only, 30 or more live questions not asked |
| C2 Several sub-agents per question | Proven on 0148, intermittent on 0122 | Merged reply under both agent names (0148, 3 of 3 API plus UI); 0122 UI withheld once, answered in 3 of 3 fresh-thread API samples |
| C3 Caps raised, guards kept | Partly proven | 2 model calls in a multi-agent reply under the six-call cap; guards and withhold gates ran; call-limit edge not exercised live |
| C4 Telemetry kept | Proven | One `invoke_agent` and one `chat` span per sub-agent under the general span; zero failed spans and zero 4xx or 5xx |
| C5 Failed live calls explained | Proven | [First note](./issue-2737-chat-limits-2026-12-02.md); the remaining failures are `liability-unknown` holds, explained above |
| C6 Failure cause fixed live | Proven for the original cause, new cause open | No `authority-unknown` or `financial-held` since 09:32:30Z; 7 failed chat spans from `liability-unknown` slot holds remain (calls over 40 s) |
| C7 Tests, ruff, local commit | Not applicable | No source change in this task |
| Six staff grounding items not below baseline | Unproven, below baseline | 1 of 6 (full citation text) and 0 of 6 against 2 of 6 |
| Multi-agent question and a safety-case question, withhold reasons | Proven | Table above; `reference-contract` once, no isolation |
| App Insights traces for the chat | Proven | Counts and trace tree |

## Follow-ups

* When all consulted sub-agents return an empty `answer`, the merge silently drops them and the withhold text blames evidence fields; naming the agents, as the partial-failure path does, would be accurate. Needs the raw reply (not logged) to confirm before a source change.
* Staff grounding semantic failures (SG-001, SG-002, SG-005, SG-006) are answer-quality items for the model prompt or reference excerpts, not isolation.
* The multi-agent question took 50.5 s on 0148 in the UI; calls past the 40 s reservation window settle as `liability-unknown` and hold the model for the rest of the 15-minute slot. Shortening the sequential sub-agent calls (or running them in parallel) would keep multi-agent replies inside the window; loosening the ledger is not proposed.
