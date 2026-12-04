---
title: Issue 2784 changes
ms.date: 2026-12-03
---

Status: implementation complete. Tier: focused (no `src/` change). Refs #2784.

## Files

* `scripts/demo/check_demo_baseline.py`: read-only checker, GET-only wrapper, Playwright staff sign-in, preflight reuse.
* `scripts/demo/test_check_demo_baseline.py`: 10 unit tests.
* `Makefile`: `demo-check` target.
* `docs/reference/research/issue-2784-live-2026-12-03.md` and its `demo-check-live.txt`: live evidence and assumptions.
* `docs/reference/README.md`, `docs/reference/log.md`: index and log entry.

## Validation

* `python3 -m unittest scripts/demo/test_check_demo_baseline.py`: 10 tests OK.
* `python3 -m ruff check scripts/demo` and `ruff format --isolated --line-length 100 --check`: clean. mypy on the checker: clean.
* Live read-only run (`python3 scripts/demo/check_demo_baseline.py`, 2026-12-03T11:37Z): exit 1; 28 PASS, 6 FAIL, 5 BLOCKED, 1 NOT RUN. The failures are rehearsal drift the reset will correct.
* `make` is not installed on this host, so the Makefile target was not executed.

## Per-criterion table

| ID | Criterion | Status |
| --- | --- | --- |
| AC1 | Script exists | Proven |
| AC2 | `make demo-check` runs it | Unproven (no `make` on host; script run directly) |
| AC3 | Read-only | Proven |
| AC4 | Per-area PASS/FAIL/BLOCKED/NOT RUN report | Proven |
| AC5 | Exit 0 only if all required pass | Proven |
| AC6 | Eight areas covered | Proven |
| AC7 | Run live read-only | Proven |
| AC8 | Unmeasurable items are BLOCKED | Proven |
| AC9 | Model-call check | Not run (opt-in) |
| AC10 | All baseline values pass live | Unproven (6 FAIL, 5 BLOCKED pending reset) |

Evidence and assumptions: [research note](../../docs/reference/research/issue-2784-live-2026-12-03.md).
