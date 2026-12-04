---
title: Withheld safety-rules question evidence (issue 2736, 2026-12-02)
description: Root cause, fix and per-criterion proof for the employee assistant abstaining on a safety-rules question
ms.date: 2026-12-02
---

Refs #2736. Synthetic demo, desktop only, owner decisions of 2026-11-18.

## Root cause

The reply shown ("The permitted sources do not cover the question") is the `abstain` kind. It remains when the model reply is unusable and the deterministic rules fallback finds no matching intent. "What are the non-compliant safety rules?" matched no intent in `chat_case_answers.INTENTS`. The case record already held the hazards, blockers and the `workflow/safety-sequence` rule, so the agent was not short of case information. The reply checks (isolation, action claim, regulatory guard, unsupported-claim tokens) were not the cause and are unchanged.

## Fix

* New `safety` intent and `_safety` answer: cited open hazards, the safety stop sequence rule and recorded blockers, with a line that a named person decides whether a rule is met.
* `safety` is rules-first (no model call) and adds only the `hazards` root for specialist skills.
* "wrong" and "issues" now read as the `blocked` intent, so "What is wrong in this case?" also has a cited fallback.

## Evidence

| Check | Result |
| --- | --- |
| Local reproduction on ZF-4 before the fix (no model: `fallback`; unusable model reply: `abstain`) | Reproduced |
| `PYTHONPATH=src:tests python3 -m unittest tests.test_chat_case_answers tests.test_chat_panel tests.test_chat_routing tests.test_chat_privacy tests.test_chat_isolation_single_model_route tests.test_regulatory_chat tests.test_chat_case_funding_sources -q` (src/core) | 197 tests, OK |
| `python3 -m mypy` (src/core) | 12 errors, identical to HEAD, none new |
| `python3 -m ruff check src tests` and `ruff format --check --line-length 100` on changed files | Pass |
| Live demo | Image `zava-forward-api:64b022a7f` predates the fix; not deployed (not authorised), credentials not read |

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Reproduce the withheld safety question | Proven locally; live unproven | Local reproduction; live needs sign-in and a deployed build |
| Determine cause (reply checks versus missing case info) | Proven | Intent gap in the fallback; record and rules already present |
| Fix without weakening privacy or role gates | Proven | No gate code changed; specialist scope adds only `hazards` as for unblock; tests |
| Telemetry keeps working | Proven locally | `invoke_agent` span test; existing model and token span tests pass |
| Regression tests | Proven | New tests in `test_chat_case_answers.py` and `test_chat_panel.py` |
| Live demo shows the fix | Unproven | Requires deployment |
