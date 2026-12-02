---
title: Issue 2708 GenAI telemetry plan
ms.date: 2026-12-02
---

Refs #2708. Tier FULL classification (src changed); the complete gate is the coordinator's. Details: [details](../details/2026-12-02-issue-2708-genai-live-details.md). Critique: [critique](2026-12-02-issue-2708-genai-live-critique.md).

* [ ] P1 `telemetry.py`: `model_call` and `usage` reach every enclosing agent span (model, provider, summed tokens); `zf.model.kind=none` for agent spans without a model call; add `general` to CAPABILITIES
* [ ] P2 `chat_panel.py`: inner `invoke_agent general` span for the general skill (stored and unstored)
* [ ] P3 `gap_check.py`: content events (fixed questions and per-item result) under `ZF_TRACE_CONTENT=1`
* [ ] P4 `ai.py`: `Ai.run` records agent-call diagnostics
* [ ] P5 Tests in existing files; run the four named core suites, ruff, mypy
* [ ] P6 Update `ama-telemetry-triage` skill, knowledge-base index and log
