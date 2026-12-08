# Plan 2026-12-08 issue 2784
Tier: focused (scripts/demo only, no src/workflow/dependency change).
- [ ] 1 Add a single retry (10 s pause) to GapReader.run_gap_check when the first response is 500 or 503.
- [ ] 2 Unit test in scripts/demo/test_check_demo_baseline.py for the retry.
- [ ] 3 Re-run unittest and ruff; live re-run of the checker.
- [ ] 4 Research note docs/reference/research/2026-12-08-issue-2784-live-r2.md with per-criterion table; log entry in docs/reference/log.md; README index if needed.
- [ ] 5 Changes record, review, preserve RPI copies under docs/reference/research/reports/2026-12-08/issue-2784-live-r2/rpi/, commit.
