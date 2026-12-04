# Issue 1837 changes, 2026-12-01

Base 90f0783cd1. Synthetic demo, desktop only, no Azure resource touched, no credential used or recorded.

Divergence: the test was drafted and run (to learn the fixture's 200 control behaviour) before this record was persisted; the final test file edits were completed after research-open. Recorded for honesty.

Changed: `src/api/tests/test_nomination_api_routes.py` adds `test_challenge_open_for_case_outside_the_proposal_is_refused_and_writes_nothing`. No source change. Evidence: [unit tests](../../../docs/reference/research/issue-1837-live-2026-12-01/unit-tests.txt) (25 OK, mypy clean), [axe result](../../../docs/reference/research/issue-1837-live-2026-12-01/axe-nomination_route_forms-result.json) (outcome passed, three form POSTs 200, zero violations).

## Per-criterion table

| # | Criterion | Status | Basis |
| --- | --- | --- | --- |
| 1 | Failing-first coverage of the three browser form submissions | Proven on main (not new) | `test_standalone_route_forms_submit_in_browser` and the browser check; fix landed earlier (#2554 and prior); failing-first history is in the 2026-11 records |
| 2 | Valid submissions succeed and retain records; JSON callers compatible | Proven | Browser check POSTs [200, 200, 200]; `test_json_charset_callers_work...`; module 25 OK |
| 3 | Negative tests: authorization, case isolation, malformed, same-origin/CSRF | Proven, one gap closed here | Existing tests plus the new challenge case-scope test, which passes |
| 4 | Browser journeys with axe, zero unexpected skips, unit tests | Proven for the standalone forms journey | axe 4.10.3 zero violations; the other two nomination browser checks not rerun here |
| 5 | Dated RPI evidence; independent exact-head review; hosted CI | Partly | Dated RPI artifacts exist; independent review and hosted CI are the coordinator's and not performed |
| 6 | Tier classification | Proven | Test-only change, focused tier, basis: no src, workflow, dependency or control change; no full receipt required |
