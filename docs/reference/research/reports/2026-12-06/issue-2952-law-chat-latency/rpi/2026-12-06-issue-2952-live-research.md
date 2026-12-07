# Research: issue 2952 Awaab's Law chat latency and repeat-ask HTTP 400

Date: 2026-12-06. Disposition: executed. Planning Readiness: Ready.
Source of truth: the goal text and the demo verification report (FAIL-2). `gh issue view 2952 -R jmservera/ama` returned "Could not resolve to an issue or pull request", so the acceptance criteria below are derived from the goal and cannot be ticked on GitHub.

## Acceptance criteria (derived)

* C1 Profile the Awaab's Law chat latency (18-46 s against a 10 s target) and locate the delay before the model call.
* C2 Fix the latency cause in src/core, src/agents or src/api.
* C3 Awaab's Law chat answers run under 10 s on the live demo after the fix.
* C4 Profile and explain the HTTP 400 "Output attribution is immutable" on a repeat ask.
* C5 Fix the 400 so a repeat ask in one thread succeeds.
* C6 Regression tests for C2 and C5; one local commit; no push.

## Live profile (App Insights, workspace log-cutover-test, 2026-12-06 20:55-21:20 UTC)

* `invoke_agent quality-evidence` span against its child `chat` span, per run: model call 3.0-5.4 s every run; time before the `chat` span 0.03-33.7 s (21.4 s at 21:04:56, 33.7 s at 21:08:01); time after the model 1.2-66.8 s. The report's "delay before the model call" is right for two runs and incomplete: the tail after the model also queues.
* Failed ask (operation 6062dbd5, 93.9 s, HTTP 400): chat span 4.0 s, then 66.8 s of untraced time before the failure.
* At 21:08:00-21:08:41 (operation 115ebdbe, 41 s) the API was saturated: more than 25 GET requests of 5-43 s that each read one `meta` row, plus 15 `db.transaction` spans that failed after exactly 15.0 s (SQL lock timeout). The chat resumed within 0.2 s of the last timeout at 21:08:32.7. Over the whole day `assistant_events` transactions reached 31 s and `assistant_tasks` 27 s.
* Container app: 1 CPU, 2 GiB, 0-4 replicas, image r17-ce500536d.

## Code findings

* `src/core/src/zava_forward/core/assistants.py` `_read_connection` states that `_transaction` holds the application-wide exclusive lock, so any ledger call that opens `port.transaction()` queues behind every other writer.
* `Consumption.dispatch_check` (ai_consumption.py) opens `port.transaction()` (the exclusive lock) on every model call, from the credential-guard in `LedgerTopicMeter.token`/the worker, only to read; it writes an alert event only when a hold applies. It sits between `reserve` and the network call, so it is a lock wait inside the quality-evidence pre-model window. Briefing fan-out on page load multiplies these waits.
* `Consumption.window_use` already uses the lock-free `reading()` connection for read-only ledger queries, so the pattern exists.
* The 400: `Consumption.output` raises `ValueError("Output attribution is immutable.")` when a row already exists for the same root or the same output id with a different root, output id or eligibility. `chat_panel.finalize` derives the output id from `chat:{tid}:{seq}`, so two asks that reach the same sequence (a retried or abandoned save whose ledger row survived, or the same ask saved twice with a different sequence) collide, and the ValueError is not a `DispatchHeld`, so `publish_output` lets it escape and the whole answer save fails with HTTP 400 even though the model call was paid and delivered.
* Nothing reads the output id back as `chat:{tid}:{seq}` (grep of src), so a root-scoped id is safe.

## Evidence limits

* The exact trigger of the live 400 (which retried save left the earlier row) is not provable from telemetry: the failing request has no exception row and no trace on the save path. The fix removes the collision class (id unique per ask) and stops an attribution conflict from failing a delivered answer.
* C3 needs the fix deployed to ca-cutover-test-demo-api and a quiet-system rerun. Not done in this task (no deployment authorised beyond reading; image build and rollout is a production-style change).

Superseded in part: the lock-free dispatch_check proposal in this note was rejected by the critique; see the critique and changes records.
