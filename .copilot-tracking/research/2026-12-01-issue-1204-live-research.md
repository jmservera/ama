# Research: issue 1204 live (2026-12-01)

Refs #1204. Synthetic demo, desktop only. Disposition: executed (opening; findings below).

Only criterion 2 is unticked (tick action, bounded closure progress, approval reconciliation). Prior notes: docs/reference/research/issue-1204-extended-window-recheck-2026-11-27.md.

## Findings

* Defect in tools/check-tick-log.py `check_ticks`: `streak` increments on every tick without an action, including ticks with no ready or unassessed work. Two legitimately idle empty ticks followed by a tick that launches work therefore raise a false `recovery` violation (reproduced: ticks 1-2 empty, tick 3 ready=1 with action and evidence gives `recovery`). The contract says two no-progress ticks, and an idle tick with nothing to do is not no-progress. A false positive on the checker for criterion 2 would reject a compliant tick_log.
* Runtime proof of criterion 2 still needs a tick_log window with extended columns; prior scans (2026-11-27) found none. No new Azure or browser evidence is relevant (prompt-behaviour criterion), so the criterion stays unproven for the demo.
* Existing test `test_third_tick_after_two_no_progress_needs_recovery` (ready=1 at full capacity, no action) must keep passing.

## Planning Readiness

Ready.
