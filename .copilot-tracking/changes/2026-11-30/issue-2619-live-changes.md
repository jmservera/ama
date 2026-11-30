# Issue 2619 changes record

Tier: FULL classification (src change). The coordinator runs the complete gate; only targeted checks were run here.

## Source changes

* src/core/src/zava_forward/core/ai_consumption.py: `_event_shape_valid` (bounded optional trace_context on any kind), `HOLD_REASONS`.
* src/core/src/zava_forward/core/chat_panel.py: `ModelUnavailable.reason`, `hold_reason_sentence`, reason in the spend-held fallback and note.
* src/agents/src/zava_forward/agents/chat.py: `unavailable()` carries an allowlisted reason.
* Tests: core test_ai_consumption, test_chat_panel; agents test_chat_model.
* Docs: docs/reference/research/issue-2619-live-chat-spend-held-2026-11-30.md (+ scripts, screens, live-chat.json), README index, log.

## Validation

* core `test_ai_consumption` and `test_chat_panel`: 112 passed. agents `test_chat_model`: 19 passed. api `test_*chat*.py`: 558 passed (1 skipped).
* ruff check and format on changed files clean; mypy core: only pre-existing errors (missing opentelemetry exporter stubs, unused ignore); agents mypy clean.
* Live: throwaway job read the real reason and was deleted; api revision `--0000254` Healthy; live chat question returned provider_outcome returned, model_calls 1. Registry returned to Disabled/Deny/no rules/exports disabled.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| Real reason found live (`meter-evidence-invalid`) | Proven |
| Fixed without weakening reconciliation | Proven (tests, bounded shape, no row removed) |
| Chat note shows the real reason | Proven by unit tests only; not observable live now |
| Deployed via documented route and verified with one live question | Proven |
| ZF_ASSIST limits and tracing unchanged | Proven (diff) |
| Partition compaction | Unproven, not needed (3674 of 10000); follow-up |
