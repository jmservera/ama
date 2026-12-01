# Plan: issue 2164 view_only guard on core write actors
1. Refuse view_only Entra principals in bulk_edits._fresh_actor, forms._actor and ResidentDecisionMixin.resident_recorder.
2. Regression test in src/core/tests/test_bulk_edits.py (fails before the change: confirmed, 2 failures JSON and SQL).
3. Targeted core tests, ruff, mypy. Tier FULL (src change) without rpi-checks --all.
4. Research note, log, index entry. Commit.
