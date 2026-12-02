# Issue 2737 research (2026-12-02)

Research disposition: executed. Planning Readiness: Ready.

## Goal

Owner request: chat limits (1-2 model calls per question, one sub-agent per question, 30 questions per thread) are too tight. Allow a question that needs several capabilities to consult several sub-agents, allow longer conversations, keep budget, safety and telemetry. Also explain why the last 11 live model calls failed.

## Current caps (src/core)

* `chat_panel.py`: `MAX_THREAD_TURNS = 30`, `CALLS_PER_REQUEST = 2` (answer plus one repair), `AGENT_DEPTH = 1`.
* `chat_routing.route_question`: exactly one agent; a tie between agents falls back to the general agent ("choose an agent to focus the answer").
* `chat_demo_meter._seed` (demo ledger authority per 15 minute slot): `max_calls=2`, `max_depth=1`, so the ledger would hold a third call or a depth-2 call (`request-call-limit`, `request-depth-limit`) even if the panel cap were raised.
* `web/chat.js` renders "a single assistant with no helper assistants" from `agent_depth`.

## Live failure analysis (App Insights appi-cutover-test, Log Analytics log-cutover-test, 2026-12-02)

* `AppDependencies` name `chat`, success false: 1339 rows, all `exception.type=DispatchHeld`, `error.type=rejected`, between 00:58Z and 22:36Z; bursts of 11 or more (19:42-19:43Z, 22:36Z).
* Container console: `AI_LIMIT_BREACH reason=authority-unknown route=workflow-only` x1375 (13:46Z to 19:43Z) and `agent-call skill=<assistant> ... calls=0 outcome=failed reason=financial-held` for `funding-evidence`, `assessment-preparation`, `works-resident-coordination`.
* Cause: the assistant capabilities run by the background scanner (`Assistants`) need a ledger authority. The demo meter seeds one only for `quality-evidence` (`assistants.py` `call()` calls `ensure_quality`) and `chat-case-conversation`. The other four capabilities never get an authority or synthetic price, so each attempt is held (`DispatchHeld authority-unknown`) and the scanner retries, producing a stream of failing `chat` and `invoke_agent` spans with no model call made (`calls=0`).
* Employee chat itself (`chat-case-conversation`) succeeded in the same period (4 successes 22:11-22:15Z, 2.6k-4.0k input tokens each).
* Secondary: two `db.transaction` failures at 22:11Z (15 s, `sql-write-lock-busy`) and one 503 on `/api/assistants`; transient SQL write-lock contention, outside this fix.
* `chat-withheld` warnings (`action-claim`, `tool-like-output`, `isolation-withheld`) are guard outcomes on probe questions, not failures.

## Design decision

* Thread turns 30 to 100. Calls per request 2 to 6 (up to 3 sub-agents, each one answer plus one repair). `AGENT_DEPTH` 1 to 2. `MAX_SUB_AGENTS = 3`.
* Router returns `agents` (role-permitted keyword matches, best first, at most 3). Two or more matches fan out; one match behaves as before; none stays general.
* Each sub-agent gets its own `invoke_workflow` span (exported as `invoke_agent <capability>`), its own model call under the same root at depth 2, and its own typed-reply check; sections are merged under the agent names.
* Chat ledger authority: `max_calls=6`, `max_depth=2`; per-slot call and token budgets unchanged.
* The demo meter also seeds the other assistant capabilities under the owner demo override (the switch quality already uses).

## Boundaries

Synthetic demo, desktop only, no push or PR. No Azure estate change by this task; the live container runs the previous image, so the live effect is not provable without a deployment the owner has not requested.
