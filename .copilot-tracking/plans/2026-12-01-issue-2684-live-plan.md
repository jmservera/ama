# Plan: issue 2684 (2026-12-01)

Tier: FULL for classification (src code changes); the complete rpi-checks gate is run by the coordinator, not here.

* [x] P1 Research live behaviour and the guard (research note).
* [x] P2 Critique once (critique file).
* [ ] P3 Code: add `withhold_reason` content-free codes to the chat turn receipt in `src/core/src/zava_forward/core/chat_panel.py`; treat the thread's own case id as known in `unsupported_claims`.
* [ ] P4 Tests: regression tests in `src/core/tests/test_chat_panel.py` (case id restated is answered; wrong id withheld with `unsupported-number`; code carries no content).
* [ ] P5 Validate: core tests, mypy, ruff; live proof record in `docs/reference/research/issue-2684-live-2026-12-01.md`; knowledge-base index and log.
* [ ] P6 Review once, commit.

Details: `.copilot-tracking/details/2026-12-01-issue-2684-live-details.md`.
