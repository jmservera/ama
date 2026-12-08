# Changes 2026-12-08 issue 2784 (r2)
Classification: focused tier (scripts/demo only; no src, workflow, dependency or gate change). Not run: rpi-checks --all; hosted CI (nothing pushed).
Files: scripts/demo/check_demo_baseline.py (gap-check retry once on 500/503; map wait 60 s, BLOCKED when no marker rendered), scripts/demo/test_check_demo_baseline.py (+3 tests), docs/reference/research/2026-12-08-issue-2784-live-r2.md and output folder, docs/reference/log.md, docs/reference/README.md.
Divergence: none. Plan item 1 extended with the map slow-render fix found in run 2.
Validation: unittest scripts/demo 68 OK; ruff check and format clean; live runs 1 to 4 (run 3 killed by shell timeout, noted).

## Per-criterion table
| Criterion | Status |
| --- | --- |
| Per-area PASS/FAIL/BLOCKED/NOT RUN, read-only | Proven |
| All named areas covered | Proven |
| Exit 0 only if all required pass | Proven |
| make demo-check | Proven |
| Law store check | Proven |
| --with-model-call path | Proven as a path |
| AI answers within 20 s budget | Unproven (3 of 6 over; shared-load latency) |
| Release expiry before 2026-12-14 11:30 CET | Unproven (no dated version via GET) |
| Consent expiry after 14 December | Unproven (private SQL) |
| AI summary permission unchecked (0029) | Unproven (resident app, no 0029 credentials) |
| Time-dependent values (option b) | Proven |
| All required pass live | Not met |
| Depends on 2781 | Met |
Detail: docs/reference/research/2026-12-08-issue-2784-live-r2.md
