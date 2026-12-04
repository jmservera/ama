---
title: Issue 2739 RPI research
ms.date: 2026-12-03
---

# Issue 2739 research

Research disposition: executed. Planning Readiness: Ready.

Issue #2739 has no acceptance checklist; criteria C1 to C7 are derived from its title in the primary evidence note [docs/reference/research/issue-2739-live-2026-12-03.md](../../docs/reference/research/issue-2739-live-2026-12-03.md).

## Findings

* General chats already emit `invoke_agent general` since 2026-12-02 22:11 UTC; proven live (115 spans, browser probe, Q1 and Q4).
* 1683 failed `chat` spans in three days; 1602 were `authority-unknown` (fixed by the demo meter seeding, none since 2026-12-02 22:50).
* Real defect: `ai.py` `_request_body` settles an HTTP 429 as `provider-unavailable` with no usage; `ai_consumption.complete_in` turns that into `held`/`liability-unknown`; `reserve` then holds every call on the slot budget. Q3 shows 429 followed by 9 and 13 held calls within seconds.
* Unproven for the demo: Foundry portal rendering (needs interactive portal), old untagged errors.

## Code anchors

* `src/core/src/zava_forward/core/ai.py` lines 363 to 371
* `src/core/src/zava_forward/core/ai_consumption.py` `complete_in` (settlement), `reserve` (liability-unknown scan)
* `src/core/tests/test_ai_consumption.py` `test_retried_failed_call_is_joined_to_every_field_and_its_output` keeps non-429 failures held

## Decision

Settle only an HTTP 429 as a zero-usage, zero-charge, not-held completion with the new closed outcome `rate-limited`. Timeouts, other HTTP errors and usage-less returns stay `liability-unknown`.
