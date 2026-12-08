---
title: Research, issue 2784 live demo-check re-proof (2026-12-08)
---

Task issue-2784-live. Refs #2784. Research disposition: executed. Planning Readiness: Ready.

## Scope

The issue has no checkbox list; its text is the acceptance criteria (read-only PASS/FAIL/BLOCKED/NOT RUN per area, exit 0 only if all required pass, `make demo-check`, law store, release expiry warning, `--with-model-call`, wow figure, time-dependent values). Prior proofs: 2026-12-03 and 2026-12-04 notes (see docs/reference/research/).

## Evidence gathered

* Live run 1: `make demo-check ARGS="--with-model-call --json"` against `ca-cutover-test-demo-api--e646b8c2dd0`, exit 2 (script exit 1): all areas PASS except AI FAIL and sensors BLOCKED. Output saved in `docs/reference/research/2026-12-08-issue-2784-live/run1.txt`.
* The three failing rows are the home-page Awaab's Law answers: `model calls 0`, origin `decision_rule`. The three case-page answers passed.
* Probe (ModelAsker, 7 asks, ids only): 1 generative answer, then 5 consecutive fallbacks with `provider_outcome spend-held`; the reply text carries `Hold reason: liability-unknown`. `/api/ai/meter` at the same time reports `held: null`, 66371 ledger rows left, 999990 window calls left.
* Source reading: `ai_consumption.py` holds the whole budget as `liability-unknown` when any reservation sharing a budget is unsettled for 40 s or settled with `held` (a call that took 40 s or more, such as the 86 s ask in run 1). `chat.py` maps that to `spend-held`.
* The held state is live ledger state. Ledger history is off limits by owner rule, so it is reported, not repaired.
* Resident app: signed in with the resident test user (read at runtime). It shows a Tebay Drive home at "Contact paused" with an "Generate AI summary" button; that is not the ZF-2025-0029 resident, so the 0029 AI-summary permission was not proven.
* Gap in the checker: the failing detail does not say why the model was not called, so an operator cannot tell a held meter from a source-check fallback.

## Not provable today

* Consent window end and release expiry: private SQL only; last read 2026-12-04 (baseline-cycle note). Not repeated: it needs a throwaway SQL job, and nothing in this issue needs a write.
