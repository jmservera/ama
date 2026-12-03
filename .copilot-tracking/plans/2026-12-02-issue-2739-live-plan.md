# Issue 2739 plan

Details: [details](../details/2026-12-02-issue-2739-live-details.md). Critique: [critique](2026-12-02-issue-2739-live-critique.md).

* [x] Phase 1 Research: App Insights query, probe, root cause
* [ ] Phase 2 Implement: `MAX_SPAN_ATTRIBUTES = 64` used by production tracer and test fixture; `model_call("none")` never downgrades a recorded model kind
* [ ] Phase 3 Tests and checks: regression tests, core suite targeted, ruff, mypy
* [ ] Phase 4 Live: re-query only; no deploy of an unmerged branch
* [ ] Phase 5 Review and commit
