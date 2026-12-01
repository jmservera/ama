# Issue 1837 plan, 2026-12-01

1. Add `test_challenge_open_for_case_outside_the_proposal_is_refused_and_writes_nothing` to `src/api/tests/test_nomination_api_routes.py` (criterion 3, case isolation for the challenge form endpoint).
2. Run the module and `test_nomination_screen`, mypy, ruff, and the standalone forms browser check with axe 4.10.3.
3. Record per-criterion table in changes; self-review; commit locally.

Tier: focused (test-only, no src change); no `rpi-checks.py --all`.
