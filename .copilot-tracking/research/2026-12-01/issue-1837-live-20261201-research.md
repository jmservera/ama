# Issue 1837 research, 2026-12-01

Scope: synthetic demo, desktop only. Base 90f0783cd1. Research disposition: executed (audit of main) and reused (prior records through 2026-11-30). Planning Readiness: Ready.

Findings:

* The fix (JSON form transport, `nomination-route-forms` handling in `nomination-routes.js`, write serialisation #2554) is on main. Docs-only re-proofs already exist for 2026-11-18 to 2026-11-30.
* Criterion 3 asks for case isolation. Existing negative tests cover acknowledgement and correction on another case path (`case_id` mismatch, `/ZF-2/resident`) and a nonexistent case for challenge (404). No test covers a challenge whose proposal does not include the addressed case.
* Code: `_res_challenge_open` in `src/core/.../resident_decisions.py` refuses with "Choose a priority suggestion that includes this case." via `_priority_includes_case`.
* In the fixture the priority ranking includes ZF-1..ZF-4, so posting the ZF-1 proposal to `/api/cases/ZF-2/resident` legitimately succeeds (200). A meaningful isolation test must exclude the case from the proposal scope.

Smallest change: one regression test, no source change. Sensitive files (sensor_consumer.py, meter fields) untouched.
