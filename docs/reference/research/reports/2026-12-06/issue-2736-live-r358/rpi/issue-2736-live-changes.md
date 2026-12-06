# Changes: issue 2736 live (2026-12-06)

Tier FULL by rule (src change); complete local gate not run here (coordinator runs gates). Hosted CI not observed (no push).

* `src/core/src/zava_forward/core/chat_case_answers.py`: `safety` intent also matches "questions ... safety" within one sentence.
* `src/core/tests/test_chat_case_answers.py`: failing phrase added; funding-wins check added.
* Evidence: [note](../../../docs/reference/research/2026-12-06-issue-2736-live-r358.md).
* Validation: 315 core chat tests OK; ruff check and format OK; mypy 3 pre-existing errors in untouched files (missing otel stubs).

## Acceptance criteria

The issue states no checklist; criteria follow the title and earlier notes.

| Criterion | Status | Evidence |
| --- | --- | --- |
| Reproduce the withheld safety question | Proven | New phrase withheld live on 0741 and 0122 |
| Determine cause | Proven | Non-adjacent "questions ... safety" not matched by rules intent |
| Fix without weakening gates | Proven locally | Intent regex only; chat tests pass |
| Regression tests | Proven | `test_chat_case_answers.py` |
| Live answers on held cases | Proven for 9 of 10 probes on r357 | safety2.json, safety3.json |
| New phrasing fix live | Unproven | Not deployed; deploy not in scope |
| Telemetry keeps working | Proven earlier, not re-queried | r345, r346 notes |
