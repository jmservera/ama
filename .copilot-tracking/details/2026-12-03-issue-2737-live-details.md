---
title: Issue 2737 phase details
description: Phase details for the latency budget and empty-answer naming
ms.date: 2026-12-03
---

## Phase 1

`src/core/src/zava_forward/core/chat_panel.py`: `time` import, `MODEL_START_BUDGET_SECONDS = 20.0`, `_clock = time.monotonic`, `_over_start_budget(started)`. `_ask` records `request_started` first; `_consult(..., started)` skips an agent once `replies` is non-empty and the budget is spent; the typed repair requires `not _over_start_budget(request_started)`.

## Phase 2

At the end of `_ask`, the "No usable reply from" note is added when `kind == "withheld"` with reason `reference-contract` and `sub_agent_failures` or unanswered agents exist.

## Phase 3

Tests: (a) all sub-agents return an empty answer, so the withheld text names both agents; (b) a controlled clock past the budget after the first call, so the second agent is not called and is named while the answer stays grounded.
