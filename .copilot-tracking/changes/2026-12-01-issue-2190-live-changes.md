---
title: Issue 2190 changes, 2026-12-01
ms.date: 2026-12-01
---

## Changes

* `src/api/tests/test_employee_chat_settle.py`: browser regression test for the demo notice (shown on hover, still shown on focus move while the pointer stays, hidden once the pointer leaves, inside a narrow viewport).

Tier: FULL classification (under `src/api`); `rpi-checks.py --all` not run (coordinator-owned).

Validation: `tests.test_employee_chat_settle` 7 tests pass; with the CSS width reverted to `22rem` the new test fails (352 > 201), so it guards the fix. `ruff check`, `ruff format --check`, `mypy` clean in `src/api`.

## Per-criterion table

| Criterion | Proven? | Basis |
| --- | --- | --- |
| Flake 1 reproduced or explained, fixed, regression test | Proven | Prior record (138 tests); on main |
| Flake 3 explained, fixed, regression test | Proven | Prior record (5 tests); on main |
| Flake 2 `late_success` explained, fixed | Explained and fixed | Settle and skills-wait tests exist; the demo notice fix now has a deterministic browser test (this change). The pure timing race itself has no deterministic test |
| No check relaxed | Proven | Diff adds one test only |
| Hosted CI, complete local gate | Unproven | Coordinator-owned; not pushed |
