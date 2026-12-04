# Changes r10
* src/core assistants.py shape_result logs a closed rejection reason (no model text); test in test_assistants_identity.py.
* docs: research note 2026-12-04-issue-2768-live-r10.md, README index, log, RPI records.
Tier FULL (src). Validation: core assistants tests 8 OK; api test_assistants 190 OK (75 skipped); ruff clean; mypy 3 pre-existing errors. No deploy, no gate run.

| Criterion | Status |
| --- | --- |
| C1 cause | Proven for dominant causes; per-reply `returned` rule unproven until deployed |
| C2 fix | Queue order proven live; hold retry on main, not deployed (image lacks 9857e27307); log fix unit-proven |
| C3 demo data | Partly: ready rows lead; clean top card unproven (named human release approval, append-only ledger, zero-suggestion baseline) |
| C4 malformed replies | Unproven: reason loggable, not deployed |
| C5 existing behaviour | Proven by suites |
| C6 live test | Proven read path on 0000347; no new screenshot, nothing new live |
