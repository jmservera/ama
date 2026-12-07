# Plan 2026-12-07: issue 2773 live pass r6

1. Add `finance.commitments.*.status` (`raised`, `approved`, `cancelled`) to `_WORKFLOW_LABELS` in `projection.py`; add one test in `test_reference_grounding.py`.
2. Run targeted tests, ruff, mypy for src/core. Tier FULL for src change (local commit; no rpi-checks --all).
3. Retry one live capture when the demo AI allowance resets; judge and record, otherwise record as unproven.
4. Write research note r6 with evidence, index and log entries, changes record with per-criterion table.
