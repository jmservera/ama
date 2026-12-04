---
title: Issue 2713 live changes
ms.date: 2026-12-02
---

Refs #2713. Tier FULL by rule (src change); the complete gate belongs to the coordinator and `rpi-checks.py --all` was not run.

## Changes made

* `src/core/src/zava_forward/core/telemetry.py`: operation `reference.read`, `zf.reference.*` annotation keys, `Observation.reference`.
* `src/core/src/zava_forward/core/lawstore.py`: read spans on `sources`, `source`, `provision`, `document`, `search`; internal calls use unwrapped helpers so a search makes one span.
* `src/core/src/zava_forward/core/reference_grounding.py`: one grounding summary span per bundle.
* `src/api/src/zava_forward/api/server.py`: refused document read recorded.
* `src/api/tests/test_reference_read_telemetry.py`: four tests; `src/api/pyproject.toml` lists the file in the existing untyped-harness mypy and ruff exemptions (same convention as `test_lawstore`).
* `docs/reference/research/issue-2713-live-2026-12-02.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Validation

* api: `test_reference_read_telemetry` and `test_lawstore` pass (49 tests, 14 skipped for missing azure-core).
* core: reference grounding, regulatory chat, rule engine and source monitor tests pass (114).
* mypy clean in `src/api`; in `src/core` three errors are pre-existing (missing OTLP exporter stubs, an unused ignore). `test_telemetry.py` has two pre-existing errors for the same missing exporter package. ruff check and format pass on the changed files.
* Not run: complete local gate, hosted CI, live deployment check.

## Overlap with #2708

Separate files and key prefix; gap rows continue as G11 to G15. A textual merge with the #2708 `telemetry.py` hunks is expected to be clean because the new keys follow `db_error_message` and the new method sits before `http_status`.

## Per-criterion table

| ID | Criterion | Status |
| --- | --- | --- |
| C1 | Why the first conversation had no `db.transaction` | Proven live (spans) and in code |
| C2 | Why grounding reads were not recorded | Proven live (no matching telemetry in two days) and in code |
| C3 | Fix with redaction-safe fields and tests | Proven by tests; unproven live (no deploy permitted) |
| C4 | Gap list documented | Proven (research note G11 to G15, index, log) |
