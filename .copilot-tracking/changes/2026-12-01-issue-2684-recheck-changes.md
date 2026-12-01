# Issue 2684 recheck changes (2026-12-01)

Status: complete. Tier FULL (src/core change); `rpi-checks.py --all` not run by the worker. Refs #2684.

## Changes

* `src/core/src/zava_forward/core/chat_case_answers.py`: `OTHER_CASE` matches a whole case id.
* `src/core/tests/test_chat_case_answers.py`: `OwnCaseIdTests` (own full id answered from rules; different full ids still redirect). 3 failures without the fix.
* `docs/reference/research/issue-2684-recheck-2026-12-01.md`, `docs/reference/README.md`, `docs/reference/log.md`.
* Azure: revision 0000290 (stray container removed) applied earlier; no throwaway resources. `sensor_consumer.py` untouched.

## Validation

* `test_chat_panel` and `test_chat_case_answers`: 91 pass. ruff check and format pass. mypy: same 3 pre-existing errors with and without the change.
* Full `src/core`: 35 failures and 22 errors in device registry, telemetry and discovery-assistant modules (missing Azure SDKs and network); none in chat code. Not compared against a clean baseline run.
* Not run: panel-level test with a multi-segment case id (needs a new fixture); live re-probe after the fix (needs an image build and deploy).

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| 1. Rejected claim identified, citation vs guard, content-free reason, guard not weakened | Proven | Tokens `3` and `confirmed`, wrong model citation, reason `unsupported-number-and-status`, guard unchanged |
| 2. Grounded answer or justified withhold with visible reason | Partly proven | Live justified withhold proven on 0000290; the fix is tested locally, not deployed, so the live grounded answer is unproven |
| 3. `/healthz` and first reply within 5 s warm, or cause documented | Partly proven | `/healthz` 0.10 s on 0000290; stray-container cause documented; chat replies 5 to 12 s from model latency |
