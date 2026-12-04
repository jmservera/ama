# Research 2026-12-04 issue 2784 demo baseline check

Disposition: executed. Planning Readiness: Ready.

Evidence: live run of `python3 scripts/demo/check_demo_baseline.py` at about 21:20Z with the existing az login and staff sign-in (credentials never printed). Result 54 PASS, 0 FAIL, 6 BLOCKED, 2 NOT RUN, exit 1. Two BLOCKED rows are required (consent expiry, release expiry): both are private-SQL values; they were read on 2026-12-04 by the issue 2786 cycle (docs/capstone/demo/baseline-cycle-2026-12-04.md lines 24-25: controls end 2029-01-01, active releases expire 2028-12-31). `make` exists now; `make demo-check ARGS=--skip-deployment` ran. Unit tests: one failure, a stale test (alert limit raised to 200 in ebe7b95303, test still used 173). No src defect found; the checker code is correct.
Prior note: docs/reference/research/issue-2784-live-2026-12-03.md (6 FAIL then, all reset by 2783 since).
