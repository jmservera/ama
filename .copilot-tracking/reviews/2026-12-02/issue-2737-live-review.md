# Issue 2737 review (2026-12-02)

Review executed once. Outcome: conformant with open items routed to later work.

## Findings

* Fixed during review: `_consult` could exceed a role's `calls_per_request` below the new default; it now stops at the role limit.
* Open (follow-up): live effect of the scanner authority fix and live span shape for sub-agents need a deploy, which was not authorised.
* Open (follow-up): the `test_demo_runs_from_this_worktree_without_inputs` core test needs `PYTHONPATH` for its subprocess (pre-existing, environmental).
* Open (follow-up): `assistants.py` fails `ruff format --check` at line 71 (pre-existing).

## Evidence

* api `test_chat_panel` 84 OK after the last edit; earlier broader run of five suites 330 OK.
* mypy in `src/core` equals the baseline (12 errors); ruff check clean.
