---
title: Issue 2741 live review
description: Single post-implementation review of the briefing item fix
ms.date: 2026-12-02
---

## Execution and outcome

Review executed once, directly, on the diff of `ai_tasks.py`, `ai_prompts.py`, `store.py`, `app.js` and `test_ai_tasks.py` against the plan, critique dispositions and changes record. Outcome: conformant for the local scope, with live proof outstanding and routed as follow-ups. No material finding is open.

## Checks

* Plan items map to the changes record; critique dispositions (unchanged top-level `verified`, separate `matched_sources`, shaping before the record write, bare case id as case ref only) are implemented.
* Withheld-value filtering covers `matched_sources`.
* Telemetry code untouched; existing briefing browser check passes.
* Targeted tests, ruff and mypy results match the changes record; the 2 telemetry errors and 12 core mypy errors are pre-existing.

## Findings routed to follow-ups

* Low: when every AI statement is dropped, top-level `verified` was computed before shaping and can still be true while the displayed text is empty. The UI shows the empty state, so nothing misleads, but a later change could align `verified` with the shaped text.
* Medium: the prompt change alters the release binding hash; the briefing release needs re-authorisation after deploy.
* Medium: no live after-state proof; redeploy was not authorised.
