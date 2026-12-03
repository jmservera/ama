---
title: Issue 2739 changes
ms.date: 2026-12-03
---

# Changes

Tier: FULL (financial ledger source change). The coordinator runs the complete gate; this worker ran only targeted checks and never `rpi-checks.py --all`. Nothing was pushed or deployed; the live demo still runs image `075d3267d`.

## Source and docs

* `src/core/src/zava_forward/core/ai_consumption.py`: closed outcome `rate-limited`; `complete_in` settles it with zero usage and zero charge, skips the returned-model equality check and keeps the 40 second age guard.
* `src/core/src/zava_forward/core/ai.py`: `_model_rate_limit` and the settlement choice; only a 429 `HTTPError` whose URL is the configured model endpoint is `rate-limited`.
* `src/core/tests/test_ai_consumption.py`: three tests (zero settlement does not hold the window and report counts; age guard; timeout and provider-unavailable stay held).
* `src/core/tests/test_ai_dispatch_marker.py`: settlement outcome per error type, including a 429 from another URL staying held.
* `src/core/README.md`, `docs/reference/README.md`, `docs/reference/log.md`, and the evidence note [docs/reference/research/issue-2739-live-2026-12-03.md](../../docs/reference/research/issue-2739-live-2026-12-03.md) with its folder of query outputs, probe script, JSON and screenshots.

## Validation

* `tests.test_ai_consumption` (51 incl. 3 new), `tests.test_ai_dispatch_marker`, `test_ai_input_bounds`, `test_ai_provider_payload_spy`, `test_data_protection` pass in `src/core`; `test_ai_consumption_api` and `test_ai_call_site_inventory` pass in `src/api`; `test_chat_model` passes in `src/agents`.
* `ruff check` passes. `python3 -m mypy` in `src/core` reports 3 errors, all in `telemetry.py` and `synthetic/device_provision.py` (missing OTLP exporter package in this environment, an unused ignore); none in changed files. `test_telemetry` shows the same 2 environment errors (missing `opentelemetry.exporter`), independent of this change.
* Not run: `rpi-checks.py --all` (coordinator), hosted CI, live redeploy.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 General chats emit `invoke_agent general` | Proven | 115 spans since 2026-12-02 22:11 UTC; probe spans in Q4 |
| C2 Span carries conversation id, provider, model kind, tokens | Proven | Q4 rows; tokens only when a model ran |
| C3 Recent failed model calls explained | Proven | Q2 reason table in the note |
| C4 authority-unknown flood stopped | Proven | none after 2026-12-02 22:50 |
| C5 A transient 429 no longer holds the slot | Fixed locally, unproven live | unit tests pass; the deployed image lacks the fix, so a redeploy and repeat of Q3 are outstanding |
| C6 Foundry Monitor renders the general agent | Unproven | portal needs an interactive session; not observed |
| C7 Old `sql_error` and untagged errors root-caused | Unproven | content-free codes, revisions gone |

## Follow-ups

* Worker-permit path (`assistants.py` 3697 to 3716, `ai.py` envelope) still maps a 429 to `provider-unavailable`; a trusted 429 signal is needed first.
* Redeploy, then re-run Q3 after a natural 429 to prove C5 live.
