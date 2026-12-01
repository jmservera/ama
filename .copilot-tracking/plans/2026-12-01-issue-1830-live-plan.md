# Plan: issue 1830 live (2026-12-01)

* Add `gap_seconds` argparse type in `tools/rpi-gate-timing.py` refusing nan, inf and negative values; use for `report --gap`.
* Add a regression test in `tools/test_rpi_gate_timing.py`.
* Tier: focused. Validate with the timing unit tests, ruff format and check.
