# Plan: issue 2202 rollback target in preflight (2026-12-01)

* [x] Phase 1: add rollback target (latest inactive revision name) to check_revisions detail in tools/demo_preflight.py; test in tools/test_demo_preflight.py.
* [x] Phase 2: run test_demo_preflight, ruff, mypy-free tool check; live read-only preflight; record changes with per-criterion table.
Tier: focused (tools, not src). Details: .copilot-tracking/details/2026-12-01-issue-2202-live-details.md
