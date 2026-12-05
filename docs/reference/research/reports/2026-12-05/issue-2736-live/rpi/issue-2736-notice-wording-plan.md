# Plan: issue 2736 notice wording (2026-12-05)

Tier: FULL (source under `src/core` changes); the coordinator runs the gates, and `rpi-checks.py --all` is not run here.

* [ ] Phase 1: add `NOTHING_RETRIEVED` and apply it at the end of `ChatPanel.ask` when withheld with no case, reference or omitted references.
* [ ] Phase 2: add the proposal-labelling and source-claim sentence to `REFERENCE_REPLY_INSTRUCTIONS`.
* [ ] Phase 3: add two focused tests in `src/core/tests/test_reference_grounding.py`.
* [ ] Phase 4: run chat tests, mypy, ruff; write changes and review records.

Details: `.copilot-tracking/details/2026-12-05/issue-2736-notice-wording-details.md`.
Critique: `.copilot-tracking/reviews/2026-12-05/issue-2736-critique.md`.
