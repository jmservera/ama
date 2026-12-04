# Changes
* src/core assistants.py: unsent finance hold stays pending 900 s (HOLD_RETRY_SECONDS) until attempts run out; telemetry.py failure_detail names hold code. Tests in src/api and src/core.
* docs: research note 2026-12-04-issue-2768-live-r5.md, screenshot, README index, log.
Tier FULL (src). Validation: api 320 tests OK; telemetry 2 pre-existing exporter errors; mypy api clean; ruff clean.

| Criterion | Status |
| --- | --- |
| C1 cause | Proven for dominant causes; `returned` rule unproven |
| C2 fix | Queue order proven live; hold retry unit-proven, not deployed |
| C3 demo data | Partly: ready rows lead; clean top card unproven (release approval needs named human, ledger append-only) |
| C4 malformed replies | Unproven (rule not logged) |
| C5 existing behaviour | Proven by suites |
| C6 live test | Proven read path and desktop screenshot; retry not live |
