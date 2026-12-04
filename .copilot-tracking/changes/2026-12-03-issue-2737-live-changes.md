---
title: Issue 2737 changes - latency budget and empty-answer naming
description: Changes record for the r324 follow-ups, with the per-criterion table
ms.date: 2026-12-03
---

Status: implementation complete. Tier: FULL (source changed); targeted tests, ruff and mypy only. `rpi-checks.py --all` was not run and no receipt exists.

## Files changed

* `src/core/src/zava_forward/core/chat_panel.py`: 20 s start budget (`MODEL_START_BUDGET_SECONDS`, `_clock`, `_over_start_budget`); `_consult` skips later agents and names them; typed repair skipped once over budget; "No usable reply from:" note added to the `reference-contract` withhold, including the case where consulted agents returned empty answers (those agents are now recorded as unanswered).
* `src/api/tests/test_chat_panel.py`: two tests.
* `docs/reference/research/issue-2737-live-latency-2026-12-03.md`, index, log, evidence folder `docs/reference/research/2026-12-03-issue-2737-live-latency/`.

## Disclosure

An early source edit was made before the `implement-start` witness. I reverted it, saved it as a patch, ran the witness (which reported the dirty source), then re-applied it. Plan decisions were not changed by this.

## Validation

* `test_chat_panel`: 86 tests OK (1 skipped, pre-existing). `test_reference_grounding`: 42 OK.
* ruff check and `ruff format --isolated --line-length 100 --check`: clean.
* `mypy` in `src/core`: 3 errors, identical on the unchanged tree (missing OpenTelemetry stubs, unused ignore).
* Live: baseline only on revision 0000325. The fix is not deployed, so no live proof of it.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| C1 Longer conversations | Unproven live (28 to 86 s per question; unit-proven) |
| C2 Several sub-agents | Proven live (baseline) |
| C3 Caps raised, guards kept | Proven by unit tests; gates untouched |
| C4 Telemetry kept | Proven live (KQL) |
| C5 Failed calls explained | Proven (SQL ledger latency) |
| C6 Failure cause fixed live | Unproven live; needs a deployment |
| C7 Tests, ruff, local commit | Proven |
| Follow-up 1 inside 40 s | Unit-proven; live unproven |
| Follow-up 2 name empty-answer agents | Unit-proven; live unproven |
