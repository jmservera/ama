# Changes: issue 1204 live (2026-12-01)

Status: complete. Tier: focused (tools only, no src change; rpi-checks --all not run).

* tools/check-tick-log.py: the no-progress streak now counts only ticks with ready or unassessed work and no action. Previously empty idle ticks extended it and produced a false `recovery` violation on the next compliant tick.
* tools/test_check_tick_log.py: `test_empty_idle_ticks_do_not_demand_recovery` (fails without the fix, passes with it).

Validation: `python3 -m unittest test_check_tick_log` in tools: 30 tests OK; the new test fails against the old checker; ruff check and `ruff format --isolated --line-length 100 --check` clean. Hosted CI not observed.

## Per-criterion table

| Criterion | State | Basis |
| --- | --- | --- |
| 1 backlog classification | Ticked in issue | Not re-audited |
| 2 tick action, bounded closure review, approval reconciliation | Unproven at runtime | Checker (now without the idle-streak false positive) and tests exist; no tick_log window with extended columns exists (scan 2026-11-27, docs/reference/research/issue-1204-extended-window-recheck-2026-11-27.md); prompt-behaviour criterion with no Azure or browser evidence |
| 3 to 6 | Ticked in issue | Not re-audited |
