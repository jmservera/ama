---
title: Issue 2739 changes record
ms.date: 2026-12-04
---

Tier: FULL (src/core changed); coordinator runs the gate; `rpi-checks.py --all` not run. Local checks: `test_ai_consumption` and `test_telemetry` pass except two pre-existing `test_telemetry` errors (missing `opentelemetry.exporter`, same without the change); ruff and format pass; mypy shows the same 3 pre-existing errors.

Changes: `ai_consumption.py` `complete` retries once after a write-lock timeout; `telemetry.py` adds `sql_write_lock_timeout`; four new tests; `src/core/README.md`; research note `docs/reference/research/2026-12-04-issue-2739-live-recheck.md` with evidence folder; index and log.

| Criterion | Status | Basis |
| --- | --- | --- |
| C1 General chats emit `invoke_agent general` | Proven | App Insights Q1, Q4 |
| C2 Conversation id, provider, model kind, tokens | Proven | Q4 (tokens only when a model ran) |
| C3 Recent failed model calls explained | Proven | Q2 |
| C4 Authority-unknown flood stopped | Proven | none after 2026-12-02 22:50 UTC |
| C5 429 does not hold the slot | Proven by sequence on 185285d3a | Q6 |
| C5b Lock-timeout settlement does not hold the slot | Fixed locally, not deployed | unit tests; no deployment authorised |
| C6 Foundry Monitor renders general agent | Unproven | needs interactive portal session |
| C7 Old untagged errors root-caused | Unproven | revisions gone; content-free codes only |
