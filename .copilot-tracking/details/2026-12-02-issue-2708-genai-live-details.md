---
title: Issue 2708 GenAI telemetry details
ms.date: 2026-12-02
---

## P1

In `Observation.model_call`, walk to every ancestor whose span is an agent invocation (do not break at the first); set model, response model, provider, kind. Keep a per-observation `model_kind` flag. In `Observation.usage`, add the tokens to each enclosing agent observation's running totals and set `gen_ai.usage.*_tokens`. On exit of an `invoke_workflow` span with `model_kind` unset set `zf.model.kind=none`. The `gen_ai.provider.name` of ancestors is set from the `chat` span's provider.

## P2

`if skill in REGISTRY or skill == GENERAL` in `_ask` and `ask_unstored`.

## P3

In `gap_check._run`, after the loop, call `telemetry.current().exchange(questions, results)` using the constant `ITEMS` text and `kind=status` lines.

## P4

In `Ai.run`, wrap the return values so `agent_diagnostics.record(skill=capability, question=user, outcome, reason, model_calls, spans=[observation])` is called once per call.

## P5

Tests: usage and provider propagation; none kind; general span; gap-check content on and off; Ai.run diagnostics.
