# Changes 2026-12-08 issue 2784
Classification: focused tier (scripts/demo only; no src, workflow, dependency or gate change). Complete gate not run; hosted CI not observed (nothing pushed).
Planned: map_route returns BLOCKED on a TimeoutError before the first click; one unit test; research note; log entry.
Files: scripts/demo/check_demo_baseline.py, scripts/demo/test_check_demo_baseline.py, docs/reference/research/2026-12-08-issue-2784-* (note, two outputs), docs/reference/log.md, docs/reference/README.md.
Validation: unittest scripts/demo 64 OK; ruff check and format clean. Live runs: see note.
Divergence: none from plan; implement-start witness qualified "source already dirty" because research outputs were saved before it (docs only, no source edit).

## Per-criterion table
| ID | Status |
| --- | --- |
| Script exists, make demo-check | Proven |
| Read-only | Proven (GET-only reader; no model-call run) |
| Four statuses per area | Proven |
| Areas covered | Proven |
| Exit 0 only if all required pass | Proven (exit 1 live; unit tests) |
| Law store | Proven (16/1313) |
| Release expiry before 2026-12-14 11:30 CET | Unproven here (checker BLOCKED; private SQL; 4 Dec SQL read only) |
| --with-model-call | Proven 2026-12-04, not re-run |
| Time-dependent values | Proven |
| Consent expiry after 14 Dec | Unproven (private SQL) |
| AI summary permission 0029 | Unproven (resident app only) |
| Exit 0 live today | Not met (Aadi identity, consent, release expiry BLOCKED; load) |
| Depends on 2781 | Met |
Detail: docs/reference/research/2026-12-08-issue-2784-demo-check-live.md
