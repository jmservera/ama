---
title: Issue 2708 GenAI telemetry review
ms.date: 2026-12-02
---

Review execution: executed once, after implementation. Outcome: conformant for the delivered
scope; two later-work items routed, no open material finding.

Assessed boundary: `telemetry.py`, `chat_panel.py`, `gap_check.py`, `ai.py`, the new tests, the
skill and the knowledge-base entries, against the changes record.

## Findings

* Privacy: `Ai._record_call` records hash, length, rows, tables and a closed reason code only;
  gap-check content is the fixed `ITEMS` text and is opt-in. No resident text is recorded. Pass.
* Non-regression: native `invoke_agent`, conversation id, `zf.db.tables`, `reference.read` and
  evidence clipping suites pass; no web files changed. Pass.
* Residual: fixes are not live-proven (no deploy permitted). Routed to follow-up 1.
* Residual: the agents-worker `dispatch.handle` path has no diagnostics. Routed to follow-up 2.
* Baseline failures (device registry SDK, exporter, installed package) are pre-existing and
  unrelated.

No second review pass is made in this task.
