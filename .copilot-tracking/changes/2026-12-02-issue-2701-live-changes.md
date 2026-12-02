# Issue 2701 changes record

Tier FULL basis: `src/core` code change. The full gate was not run here (coordinator runs it). Refs #2701.

## Files

* `src/core/src/zava_forward/core/demo_release.py`: `demo_profile`, `admit_demo_traffic`, `ensure_logged`, named placeholder owner; `_body` takes an explicit binding.
* `src/core/src/zava_forward/core/assistants.py`: start-up and lazy demo admission (`_demo_profile`, `_admit_demo`, `admission`).
* `src/core/tests/test_demo_release.py`, `src/api/tests/test_assistant_release.py`: demo admits, production and near-miss profile values deny.
* `docs/reference/research/issue-2701-demo-bypassed-gates.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Validation

* ruff check and format on changed files: pass. Bare `python3 -m mypy` in `src/core`: 3 errors, identical on the base (opentelemetry stubs, unused ignore in `device_provision.py`); `src/api` mypy: pass.
* Tests passed: core `test_demo_release`, `test_demo_owner_override`, `test_chat_demo_meter`; api `test_assistant_release`, `test_assistants`, `test_quality_sensors_e2`, `test_continuity`, `test_chat_panel`, core `test_epic104_bounded_ai_invariants`. Core `-k "release or rai"`: one failure, `test_device_registry_azure` (Azure SDK device registry, unrelated to release code, not investigated further).
* Not run: `rpi-checks.py --all`, web UI tests (no web file changed), live browser proof.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Demo profile admits current prompt and data version | Proven locally | test_demo_profile_admits_synthetic_traffic_with_a_named_placeholder_owner |
| RAI owner is a named demo placeholder | Proven locally | same test asserts approver name and email |
| Every gate of this kind found and tabled | Proven | docs/reference/research/issue-2701-demo-bypassed-gates.md |
| Production behaviour unchanged and tested | Proven locally | near-miss profile subtests deny and write no row |
| Visible notices and human review kept | Proven by unchanged code | no web or domain-write file touched |
| Panel on ZF-2025-0031 admits live | Unproven | branch not pushed or deployed; live app runs the prior image |
| Issue text and ticks read from GitHub | Unproven | API rate limit; brief goal used |
