---
title: Issue 2713 live plan
ms.date: 2026-12-02
---

Refs #2713. Tier FULL by rule (src code changes); the coordinator owns the complete gate.

* [x] P1 `telemetry.py`: add operation `reference.read` (INTERNAL span), closed annotation keys `zf.reference.*` and `Observation.reference(...)`.
* [x] P2 `lawstore.py`: wrap `sources`, `source`, `provision`, `document` and `search` in `reference.read` with kind, source id, version, ordinal, result count, byte count, and query length and hash for search.
* [x] P3 `reference_grounding.py`: one `reference.read` summary span per grounding call (kind `grounding`, sources kept, results excluded).
* [x] P4 `server.py`: record the refused document read (403) as `reference.read` outcome `refused`.
* [x] P5 Tests: new `src/core/tests/test_reference_read_telemetry.py`; run `test_telemetry.py` and api `test_lawstore.py`; mypy and ruff.
* [x] P6 Docs: research note with live evidence, gap rows G11 onward, index and log entries.

Details: [details](../../details/2026-12-02/issue-2713-live-details.md). Critique: [critique](../../reviews/2026-12-02/issue-2713-live-critique.md).
