---
applyTo: '.copilot-tracking/changes/2026-12-03-issue-2736-live-isolation-reason-changes.md'
---

# Plan: skip one-word upload reasons in the isolation gate

* [x] Phase 1: identify the colliding value (done, see research).
* [ ] Phase 2: add `_is_one_word_upload_reason` in `projection.py`, use it in `withheld_case_values` and `out_of_scope_values`.
* [ ] Phase 3: tests in `src/core/tests/test_reference_grounding.py` (skip works; multi-word and 7-letter reasons still withheld; chat-level isolation-withheld preserved).
* [ ] Phase 4: core tests, ruff, mypy; knowledge-base note, index, log.
* [ ] Phase 5: commit locally; coordinator deploys. Live re-run only possible after a deploy, record as unproven otherwise.

Tier FULL (src change); `rpi-checks.py --all` not run by this worker.
