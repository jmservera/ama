# Changes: issue 1830 live (2026-12-01)

Status: implemented, focused tier (read-only analysis tool; no gate semantics, receipt scope or security control change).

## Files

* tools/rpi-gate-timing.py: `report --gap` now rejects nan, inf, negative and non-numeric values (exit 2).
* tools/test_rpi_gate_timing.py: regression test; fails 3 subtests without the fix.
* docs/reference/research/issue-1830-live-r19-2026-12-01.md: research note.

## Validation

`python3 -m unittest test_rpi_gate_timing` 33 tests OK; ruff format and check clean. No full gate, no hosted CI observed, no live Azure.

## Criteria

| Criterion | Status |
| --- | --- |
| 1. Multi-receipt critical path and timing | Unproven: no verified full receipt retained on this host; tool exists and now refuses bad `--gap` |
| 2. Preflight entry point, 320px and #1828 demonstrations | Unproven here: preflight exists on main; 320px/#1828 demonstration not re-run in this loop |
| 3. Focused tests and before/after benchmark | Partly proven: focused test added; no optimization implemented so no benchmark |
| 4. Independent exact-head review, hosted CI | Unproven: original review only; independent and hosted review not performed |
