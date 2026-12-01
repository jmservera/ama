# Changes: issue 2164 live
* src/core/src/zava_forward/core/bulk_edits.py, forms.py, resident_decisions.py: refuse view_only Entra principals.
* src/core/tests/test_bulk_edits.py: regression test (fails without the change, JSON and SQL).
* docs/reference/research/issue-2164-view-only-core-actors-2026-12-01.md, README index, log.
Validation: tests.test_bulk_edits and six form suites OK; ruff OK; mypy same 3 pre-existing errors. Tier FULL by intent; coordinator runs gates. Witness qualification: the test edit predates implement-start.

| Criterion | Status |
| --- | --- |
| Decide bound Entra staff inherit roster scope | Proven (6a03928ccb) |
| Test view_only with eligible role | Proven (new core test) |
| Test scope bypass | Proven (assistants and sensor tests) |
| Live restricted-roster behaviour | Unproven (needs live roster edit; excluded for demo) |
