---
title: Issue 2708 GenAI telemetry gaps research
ms.date: 2026-12-02
---

Refs #2708. Research disposition: executed. Planning Readiness: Ready. Synthetic demo, desktop only; live revision 0000311 (image 32851ad88).

Full evidence and gap table: [docs/reference/research/issue-2708-genai-2026-12-02.md](../../docs/reference/research/issue-2708-genai-2026-12-02.md).

## Summary

* G1: `Observation.usage` writes tokens only on the `chat` span; `model_call` already copies model fields to the enclosing agent span; provider on `invoke_agent` is a start-time default; no content event for gap-check; an abstained check has no model and does not say so.
* G2: briefing runs through `Ai.run`, whose facts come from the in-memory store, so the db spans only show `assistant_events`; `Ai.run` records no agent-call diagnostics; prompt text holds resident names and `redact` does not mask names.
* G3: `general` has no inner `invoke_agent` span (not in REGISTRY or CAPABILITIES); the outer `employee-assistant` misses the model because `model_call` stops at the inner agent span.
* Code to change: `telemetry.py`, `chat_panel.py`, `gap_check.py`, `ai.py`. Tests: `test_telemetry.py`, `test_chat_panel.py`, `test_agent_diagnostics.py` (existing files).

## Planning Readiness

Ready.
