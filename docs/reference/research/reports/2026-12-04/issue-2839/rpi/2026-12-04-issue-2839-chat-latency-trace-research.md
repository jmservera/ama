# Issue 2839 research: employee chat latency and trace lookup

Date: 2026-12-04. Research disposition: executed. Planning Readiness: Ready.
Scope: synthetic demo, resource group `ama`, app `ca-cutover-test-demo-api`. Read-only live asks create one chat thread each; no Azure change.

## Findings

* Live baseline before any change (home page, skill quality-evidence, runbook question, 3 runs): 21.2 s, 14.4 s, 31.6 s, one model call each. Span timelines from Application Insights are in `docs/reference/research/issue-2839-live-2026-12-04/evidence/spans-before.txt`.
* Timeline shape: the `chat` model span is 2.6 to 5.0 s. Time before the first reference read is 1.4 to 3.6 s. After the settle transaction there is an unspanned stretch of 8.9 s, 13.4 s and 23.5 s before the request ends. That stretch is 60 to 75 percent of the wait.
* Reference reads: each grounding makes a wrapper read, a search read and one read per provision. The chat turn grounds twice, before the model call and again after it (the scope recheck in `chat_panel._ask`). Local count with the law fixture: 8 reads, of which 4 are per-provision reads that one batched query can replace.
* Transactions (`db.transaction` spans): local reproduction gives 5. Two (`price`, `authorize` in `chat_demo_meter._seed`) occur only on the first turn of each 15 minute slot on a replica (the API scales 0 to 4 replicas); 2 of 3 live runs show them. Three are the financial ledger (`reserve`, `dispatch_check`, `complete`) and are required.
* The post-model stretch contains repeated screening over every case: `projection.out_of_scope_values` scans all cases (443 in the demo) and runs 6 times per turn (3 times via `chat_resume`, 3 times via `ChatIsolation._withheld`). It is the one repeated whole-store computation found; local cost scales linearly with the case count (about 35 ms per call at 445 small cases, so about 0.2 s per turn on a fast workstation). Its live share is not measured; no in-container profiler is available without a deploy.
* Trace id: since #2828 each answer's usage line starts with `Conversation id: CT-...` (`chat.js`); `trace_context` is already added to `assistant_events` bodies (`assistants.event`). The runbook says to paste the id into Foundry but does not list the lookup steps or a bookmarked fallback link for the chat span.

## Constraints kept

Answer content, `unsupported_claims` rules and the `ai_consumption` event shape stay unchanged. The post-model recheck (role, scope, reference bundle) stays and uses fresh data.

## Follow-ups

Profile the post-model stretch inside the container after a deploy; pre-seed the next slot's meter in the background to drop the two seeding transactions.
