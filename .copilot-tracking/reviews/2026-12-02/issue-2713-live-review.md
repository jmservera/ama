---
title: Issue 2713 live review
ms.date: 2026-12-02
---

Review executed once after implementation. Boundary: the working-tree diff for #2713 against `481e2837e7`. Outcome: conformant, no blocking findings; routed work is follow-up only.

* Redaction: spans carry identifiers, counts, sizes and a query hash only; a canary phrase, provision text, heading path, URL and provision id are asserted absent.
* Behaviour: public `LawStore` methods return the same values; internal calls use unwrapped helpers, so one search is one span. Missing ids still raise `KeyError`.
* Validation: new and related api and core suites pass (`test_reference_read_telemetry`, `test_lawstore`, `test_gap_check`, `test_chat_panel`, `test_resident_aoai`, grounding, regulatory chat, rule engine, source monitor). Two `test_telemetry` errors and three core mypy errors are pre-existing and caused by a missing OTLP exporter package.
* Not proven: the live spans (no deploy permitted).

Follow-ups: deploy and query `reference.read` live; decide on `ZF_TRACE_CONTENT` in the live app (G15); add a route class to bare `GET` spans for other routes (G13).
