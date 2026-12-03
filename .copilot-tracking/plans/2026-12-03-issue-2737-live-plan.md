---
title: Issue 2737 plan - latency budget and empty-answer naming
description: Plan for the two r324 follow-ups in chat_panel.py
ms.date: 2026-12-03
---

* [ ] Phase 1: add `MODEL_START_BUDGET_SECONDS` (20 s) and a patchable `_clock`; start the budget at the top of `_ask`; `_consult` skips later sub-agents past it and names them; the repair call is skipped past it. Details: [details](../details/2026-12-03-issue-2737-live-details.md).
* [ ] Phase 2: append the sub-agent note to the `reference-contract` withhold text when agents returned no usable reply.
* [ ] Phase 3: two unit tests in `src/api/tests/test_chat_panel.py`; run `test_chat_panel` and `test_reference_grounding`, ruff, mypy in `src/core`.
* [ ] Phase 4: live baseline note with per-criterion table in `docs/reference/research/`, index and log; commit locally.

Tier: FULL applies (src change); no `rpi-checks.py --all` by brief, the coordinator runs gates.
