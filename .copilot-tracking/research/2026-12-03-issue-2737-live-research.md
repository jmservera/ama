---
title: Issue 2737 research - multi-agent reply latency and empty-answer naming
description: Research for the two r324 follow-ups: finish multi-agent chat replies inside the 40 s ledger reservation window, and name empty-answer sub-agents in the total-failure withhold text
ms.date: 2026-12-03
---

## Scope and disposition

* Task: follow-ups from the r324 verify (commit `077c4899ee`, branch `test/verify-r324-live-20261203T093454Z`, not an ancestor of this branch). (1) multi-agent replies finish inside the 40 s reservation window; keep isolation-withheld and unsupported_claims gates, do not edit `ai_prompts.py`. (2) name empty-answer sub-agents in the total-failure withhold text.
* Synthetic demo, desktop only. Live Azure authorised (resource group `ama`); credentials read at runtime, never printed. Nothing deployed or changed in Azure.
* Research disposition: executed. Planning Readiness: Ready.
* Issue 2737 has no tick boxes; the criteria C1 to C7 are in [the first 2737 note](../../docs/reference/research/issue-2737-chat-limits-2026-12-02.md) and are carried in the changes record.

## Findings (code)

* The ledger (`ai_consumption.py`) holds the model for the rest of the 15-minute slot with `liability-unknown` when a reservation settles 40 s or more after it was taken (`complete_in`, `dispatch_check`) or when an older reservation is still uncompleted after 40 s (`reserve_in`). A reservation covers one provider call: reserve, `dispatch_check`, the HTTP request (20 s socket timeout), then `complete`.
* `ChatPanel._ask` runs sub-agents one after another in `_consult`, then up to one repair call per reply, with no limit on how late in the question a further call may start. The six-call cap bounds calls, not elapsed time.
* When every sub-agent reply fails the typed parse, `_ask` sets `REFERENCE_CONTRACT_WITHHELD` and never names the agents; `SUB_AGENT_MISSING_NOTE` is appended only for `kind == "answer"`.

## Findings (live, revision 0000325, image 8ebc88b9a, 2026-12-03 10:07Z to 10:14Z)

Eight multi-agent questions as the test user, two phrasings on 0122 and 0148 ([samples](../../docs/reference/research/2026-12-03-issue-2737-live-latency/baseline-325-samples.json)). Wall time per answer ranged from 27.7 s to 86.4 s.

* The model is not the slow part. The 86.4 s answer (operation `99419efe`) had two `chat` spans of 17.05 s and 13.97 s that each contain three `db.transaction` spans of 3.7 s to 5.5 s (reserve, `dispatch_check`, `complete` on the Standard S0 SQL database); the model call inside them takes about one second. A similar answer (`4b27e1de`) with 0.5 to 0.8 s transactions took 45.7 s in total. [Trace trees](../../docs/reference/research/2026-12-03-issue-2737-live-latency/kql-slow-multi-agent-traces.txt).
* About 13 s to 14 s pass before the first model call and 12 s to 15 s after the last one (reference reads, isolation, case lookups), so a two-agent reply runs 45 s to 86 s when SQL is busy. The earlier r324 note records the same shape: 0148 multi in 50.5 s with two spans of 1.3 s and 1.6 s.
* r324 failure at 09:51:46Z: the second sub-agent call (funding-evidence) was held `liability-unknown` after 3.2 s in its chat span; no `chat` span in the window ran longer than 12 s, so the hold follows ledger transaction time, not provider time. A single long reservation is therefore driven by SQL latency, and the more calls started late in a slow question, the more likely one crosses 40 s.
* The r324 `reference-contract` withhold on 0122 (reply_chars 0) is not reproduced in these 8 samples: 0122 multi phrasing 1 returned a deterministic answer without a model call (calls 0) and phrasing 2 an answer with calls 1; 0148 phrasing 1 merged two named agents. The raw sub-agent text is not logged, so the cause of the empty answers stays unproven.

## Options

* A. Time budget in `chat_panel.py`: a further sub-agent or repair call starts only within the first 20 s of the question; later agents are named as having no usable reply. Keeps all gates and prompts. Chosen.
* B. Cut SQL transactions per call (for example make `dispatch_check` a read) or change the 40 s ledger rule: touches financial controls, out of scope for a latency follow-up. Recorded as follow-up.
* C. Deploy the fix to the live demo to test it: changes the shared demo estate, which the brief forbids; not done.

## Evidence boundary

The fix is proven by unit tests with a controlled clock. A live run of the fix is not possible without a deployment, so live proof of the change stays unproven for the demo and the baseline above is the before state.
