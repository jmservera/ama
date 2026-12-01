# Issue 2684 recheck plan (2026-12-01)

Tier: FULL (source change in src/core). The worker does not run `rpi-checks.py --all`; the coordinator runs gates.

* [ ] Phase 1: change `OTHER_CASE` in `src/core/src/zava_forward/core/chat_case_answers.py` to match a whole case id.
* [ ] Phase 2: regression tests in `src/core/tests/test_chat_case_answers.py` (own full id answered from rules; a different full id still redirects) and `test_chat_panel.py` (a reply that states a true funding route and status but cites only blocker sources is rescued by the cited rules answer; the figure guard still withholds the generative text).
* [ ] Phase 3: run targeted core tests, mypy and ruff in `src/core`.
* [ ] Phase 4: live re-probe of the new code needs an image build and deploy, which is out of worker scope; record as unproven.

Details: [details](../details/2026-12-01-issue-2684-recheck-details.md). Critique: [critique](./2026-12-01-issue-2684-recheck-critique.md).
