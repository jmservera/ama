---
title: Issue 2781 changes record, second live pass 2026-12-04
---

Refs #2781. Tier: FULL for the `src/core` change (classification: security-neutral behaviour fix to an AI output path; `rpi-checks.py --all` not run by instruction; the coordinator runs gates). Local commit only.

## Changes

* `src/core/src/zava_forward/core/gap_check.py`: `incomplete` flag; no item is called "likely missing" when a readable file went unanswered; chat text says so.
* `src/api/tests/test_gap_check.py`: two tests (partial read; complete read unchanged).
* `docs/capstone/demo/demo-baseline.md`, `docs/reference/README.md`, `docs/reference/log.md`: gap-check live reading, index, log.
* `docs/reference/research/issue-2781-live-2026-12-04-r2.md` and folder: evidence.

## Validation

* `src/api` full unittest discover: 4816 tests OK (704 skipped).
* `src/core` ruff check and format check on changed files pass; mypy reports 3 errors in `telemetry.py` and `device_provision.py` (missing otlp exporter stubs, unused ignore), unrelated and pre-existing.
* `test_telemetry` has 2 errors from the missing `opentelemetry.exporter` module in this environment, unrelated.
* Live: baseline check 34 PASS, 0 FAIL, 6 BLOCKED, 1 NOT RUN. Not run: web UI change (none), manifest hash (no browser-check script touched), `rpi-checks.py --all`.

## Per-criterion table

| Id | Criterion | Status | Reason |
| --- | --- | --- | --- |
| C1 | Single-source spec | Proven | demo-baseline.md |
| C2 | ZF-2025-0031 checklist, owner, funding and resident blocked, handoff, 0 suggestions | Proven live | check rows PASS |
| C2a | Gap check lists Design and Consent likely missing | Unproven, contradicted live | Non-deterministic model, 429s; prepared result is the demo route |
| C2b | Abstain fallback | Proven live (3 runs) and by unit test | evidence/gap-check-*.json |
| C3 | ZF-2025-0029 choices unchecked | Proven live | resident app read |
| C4 | Cohort 10/10, 0030 fresh, 0355 | Proven live at 10:30 UTC | recheck 09:00 UTC on D |
| C4b | Consent expiry after 14 Dec | Proven by 2786 SQL read 04:59 UTC | not re-read; no API |
| C5 | Law store 16/1,313 | Proven live | check row |
| C6 | Release 2701 validity, no auto re-issue | Proven by 2786 SQL read | not re-read |
| C7 | Ledger and traces never deleted | Proven as decision | append-only |
| C8 | Portfolio figure | Generator proven; live partial | X live only for 133 cases (28) |
| C9 | Option (b) time values | Proven | check rows |
| C10 | [confirm] items resolved | Proven | 3 Dec note |
| C11 | Live baseline met | Met except two required API-unreadable rows covered by the 2786 SQL read | 0 FAIL |
| C12 | 09:00 UTC rerun on D | Unproven | future event |

Follow-ups: show a partial-read notice in the web gap-check output (web gates apply); rate-limit headroom for the Decision endpoint before the panel.
