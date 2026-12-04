# Changes 2026-12-04 issue 2784
Classification: focused tier (test-only edit in scripts/demo; no src, workflow, dependency or gate change). Complete local gate not run; hosted CI not observed (nothing pushed).
Files: scripts/demo/test_check_demo_baseline.py (stale alert-limit test); docs/reference/research/issue-2784-live-2026-12-04.md and its two output files; docs/reference/log.md.
Divergence: the test edit was made during research, before the implement-start witness; recorded here.
Validation: unittest scripts/demo 60 OK; ruff check and format clean; live checker 54 PASS/0 FAIL/6 BLOCKED/2 NOT RUN.

## Per-criterion table
| ID | Status |
| --- | --- |
| AC1 exists | Proven |
| AC2 make demo-check | Proven |
| AC3 read-only | Proven |
| AC4 per-area statuses | Proven |
| AC5 exit rule | Proven |
| AC6 areas covered | Proven |
| AC7 law store, wow figure | Proven |
| AC8 BLOCKED not guessed | Proven |
| AC9 release expiry | Partly proven (2786 SQL read, not by checker) |
| AC10 --with-model-call | Unproven (mutates demo records; not run) |
| AC11 exit 0 live | Unproven (consent and release expiry need private SQL; AI summary permission needs resident app) |
Detail: docs/reference/research/issue-2784-live-2026-12-04.md
