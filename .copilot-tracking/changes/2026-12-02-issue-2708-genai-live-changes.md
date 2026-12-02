---
title: Issue 2708 GenAI telemetry changes
ms.date: 2026-12-02
---

Refs #2708. Tier FULL (src changed); `rpi-checks.py --all` was not run. Live revision 311 does not
contain these fixes and no deploy is permitted, so fixes are proven by unit tests only.

## Files changed

* `src/core/src/zava_forward/core/telemetry.py`: model calls now reach every enclosing agent span
  (model, deployment, kind, provider, summed tokens); `zf.model.kind=none` when no model ran;
  `general` added to `CAPABILITIES`.
* `src/core/src/zava_forward/core/chat_panel.py`: `general` chats open their own agent span.
* `src/core/src/zava_forward/core/gap_check.py`: fixed-text exchange recorded only under
  `ZF_TRACE_CONTENT=1`; outcome and failure reason annotated.
* `src/core/src/zava_forward/core/ai.py`: `Ai.run` records agent diagnostics (hash, length, rows,
  tables, outcome, closed reason code); no prompt or response text.
* Tests: `test_telemetry.py`, `test_chat_panel.py`, `test_agent_diagnostics.py`.
* Skill `ama-telemetry-triage`, knowledge-base index and log, research note
  `docs/reference/research/issue-2708-genai-2026-12-02.md`.

## Validation

* Targeted core tests (`test_db_transaction_tables`, `test_telemetry`, `test_chat_panel`,
  `test_reference_grounding`, `test_agent_diagnostics`, `test_ai_decision`, `test_ai_eval`) pass,
  except 2 `test_telemetry` errors (`opentelemetry.exporter` missing) that fail identically on base.
* Full core suite: 4582 run, 35 failures and 22 errors, all in `test_device_registry_azure` (Azure
  SDK missing), the 2 exporter errors, and `test_discovery_assistant_demo` (installed package
  absent); the demo test fails identically on base.
* `src/api`: `test_reference_read_telemetry`, `test_briefing_hax_states`, `test_assistants`,
  `test_assistants_dispatch`, `test_error_logging` pass.
* `ruff check` clean; `mypy` 12 errors, same as base.
* Not run: hosted CI, live verification after deploy.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 root cause fixed | Proven in code and tests by PR #2720; live proof partial | 0 "busy with results" errors in 9348 spans since rev 311 (supporting, not proof) |
| C2 per-call diagnostics | Proven live for chat and background tasks; `Ai.run` proven by tests only | Chat spans carry `zf.question.sha256`, `zf.db.rows_read`, `zf.db.tables`; briefing had 0 of 23 before this change |
| C3 gap list documented | Proven | Research note gap table G1a-d, G2a-c, G3, G3b |
| C4 tests | Proven | New tests listed above, passing |
| G1 gap-check model and tokens, provider | Gap proven live; fix proven by unit tests | Ops `8cbe4d97...`, `21596c8f...` |
| G2 briefing no prompt, tables | Gap proven live; fix (diagnostics, deliberately no text) proven by unit tests | Briefing facts are in memory, so SQL shows only `assistant_events` |
| G3 `general` no agent span | Gap proven live; fix proven by unit tests | `general` chats show `chat` only |
| Live proof of fixes | Unproven | No deploy permitted for the demo task |

Non-regression: native `invoke_agent`, conversation id inheritance, `zf.db.tables`,
`reference.read`, evidence clipping and the Read saved document button are covered by the passing
suites above; no web files changed.
