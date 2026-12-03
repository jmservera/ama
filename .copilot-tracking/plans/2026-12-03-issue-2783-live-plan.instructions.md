---
applyTo: '.copilot-tracking/changes/2026-12-03-issue-2783-live-changes.md'
---
<!-- markdownlint-disable-file -->
# Plan: demo baseline reset (issue 2783)

Details: [details](../details/2026-12-03-issue-2783-live-details.md). Research: [research](../research/2026-12-03-issue-2783-live-research.md). Critique: [critique](../challenges/2026-12-03-issue-2783-live-critique.md).

Tier: focused (no `src/` change). Checks: unit tests for the script, ruff check and format, mypy on the script, read-only live dry run.

* [ ] Phase 1: `scripts/demo/reset_demo_baseline.py` (guards, snapshot, planner, apply, report, CLI)
* [ ] Phase 2: `Makefile` target `demo-reset` and `scripts/demo/README.md`
* [ ] Phase 3: tests `scripts/demo/test_reset_demo_baseline.py` with a fake API
* [ ] Phase 4: live read-only dry run, research note in `docs/reference/research/`, log and index entries
* [ ] Phase 5: changes record with per-criterion table, review, commit
