---
title: Issue 2739 plan
ms.date: 2026-12-03
---

# Plan

Tier: FULL for the src change (financial ledger, security-sensitive); the coordinator runs the gate, this worker runs targeted tests, mypy and ruff only.

* [x] Phase 1 Research evidence note and live probe (done)
* [ ] Phase 2 Ledger: add closed outcome `rate-limited` to `ai_consumption.complete_in` (zero usage, zero charge, not held, model check skipped, age guard kept)
* [ ] Phase 3 `ai.py`: pass `rate-limited` only for a 429 HTTPError from the configured model endpoint after dispatch
* [ ] Phase 4 Tests in `src/core/tests/test_ai_consumption.py`: 429 does not poison later reserve; boundary at 40 seconds; timeout and 5xx stay held; report counts
* [ ] Phase 5 Update `src/core/README.md` outcome vocabulary; knowledge-base log entry and index entry
* [ ] Phase 6 Validate (targeted tests, mypy, ruff), changes record with per-criterion table, review, commit

Details: [.copilot-tracking/details/2026-12-03-issue-2739-live-details.md](../details/2026-12-03-issue-2739-live-details.md)
