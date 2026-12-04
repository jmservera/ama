# Issue 2701 plan

1. Add `demo_profile`, `admit_demo_traffic` to `src/core/.../demo_release.py` (assistants REGISTRY and legacy TASKS, named demo owner, 7 days).
2. Call it from `assistants.Service.__init__` (after migrate) and lazily from `Service.admission`.
3. Tests in `src/core/tests/test_demo_release.py` and `src/api/tests/test_assistant_release.py`: demo admits and shows notices, production/unset still denies, in-force release not superseded.
4. Gate table in `docs/reference/research/issue-2701-demo-bypassed-gates.md`; index and log entries.
5. ruff, mypy, targeted tests.
Tier FULL (src change).
