---
title: Issue 2737 research - live verification of revision 0000324
description: Research record for the live check of the isolation-reason fix (#2774) on the demo
ms.date: 2026-12-03
---

## Scope and disposition

* Task: verify live, as the test user, that revision `ca-cutover-test-demo-api--0000324` (image `075d3267d`, main 075d3267d) carries the isolation-reason fix (#2774); rerun the six staff grounding items against the 2 of 6 baseline; ask the multi-agent and a safety-case question and report withhold reasons; check App Insights traces. Synthetic demo, desktop only.
* Research disposition: executed. Planning Readiness: Ready (docs and evidence only; no defect found that justifies a source change).
* Issue 2737 has no tick boxes; criteria C1 to C7 come from [issue-2737-chat-limits-2026-12-02.md](../../docs/reference/research/issue-2737-chat-limits-2026-12-02.md).
* Revision check at 2026-12-03T09:36Z: `ca-cutover-test-demo-api--0000324`, image `crcutovertestrzsrg.azurecr.io/zava-forward-api:075d3267d`, Healthy, 100% traffic, created 09:32:06Z.
* Reusable scratch helpers (login, chat, staff grounding capture) sit outside the repository in `~/.local/share/ama/live2737`; they read credentials at runtime and never print them.

## Findings

Full evidence: [the live verification note](../../docs/reference/research/issue-2737-live-verify-r324-2026-12-03.md) and its evidence folder.

* The #2774 isolation fix is live: no `isolation-withheld` on 6 chat questions, 6 staff grounding captures and 6 API samples (revisions 0000322 and 0000323 withheld everything with `match_len=6`).
* Safety question answered on 0122 and 0148 (deterministic rule answer). Multi-agent question answered on 0148 (merged under agent names, spans per sub-agent), withheld once on 0122 with `reference-contract` (`reply_chars=0`, both sub-agents called), answered 3 of 3 in fresh threads.
* Staff grounding: 0 of 6 (citation ids only) and 1 of 6 (full citation text) against 2 of 6 baseline; five answers, SG-004 abstention.
* App Insights: spans per agent kept, no 4xx or 5xx. 7 failed `chat` spans after the deploy trace to `liability-unknown` slot holds (reservation settled after 40 s), not to the original `authority-unknown` cause.
* Hosted judging used throwaway evaluator version 9 and two evaluations; all deleted.

## Options considered for the empty-answer withhold

* A. Change `chat_panel` so sub-agents that return an empty `answer` are named in the total-failure text: touches src (FULL tier), and the raw reply is not logged, so the cause is unproven. Rejected for now, recorded as a follow-up.
* B. Docs and evidence only. Chosen.
