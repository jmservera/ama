# Changes: issue 2627 (2026-11-30)

Tier: FULL by classification (src change and a SQL index); the coordinator runs the gates, no `rpi-checks.py --all` was run here.

## Files

* `src/core/src/zava_forward/core/ai_consumption.py`: incremental, count-verified `_read` cache; `window_use` via lock-free `reading()` and ISO-time parsing (fixes a latent str/float TypeError that hid the usage warning).
* `src/core/src/zava_forward/core/assistants.py`: `reading()` wrapper; `ix_assistant_events_task (task_id, at)` in SQLite DDL and the SQL Server `migrate`.
* `src/core/tests/test_ai_consumption.py`: four tests.
* `docs/reference/research/issue-2627-perf-ledger-read-2026-11-30.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Divergence

A 30 s backoff for refused seeds was tried and reverted: `test_ledger_refusal_is_logged_and_not_cached` requires an immediate retry.

## Validation

* Ledger suites (consumption, demo, safety, breakdown, chat_demo_meter): 74 tests OK.
* Full `src/core` discovery: 4496 run, 35 failures and 22 errors, all in IoT device provisioning and the installed-command demo (missing Azure SDK or installed package in this environment); none touch the ledger. Not compared with a clean baseline run.
* `src/api` chat_panel, continuity, mssqlstore: 376 OK (258 skipped).
* mypy in `src/core`: 3 errors, same 3 as without the change (opentelemetry stubs, device_provision). ruff check clean.
* Hosted CI for the exact head: not observed (no push).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Cache the seeded meter per slot | Proven (already present) | `chat_demo_meter._seed` flag and its idempotence test |
| Avoid full-partition reads per reserve | Proven locally | new read-cache tests |
| Caching or paging for slow endpoints | Unproven | no endpoint defect found; lock-shared waits |
| Meter validation and ZF_ASSIST_* unchanged | Proven | no edit; ledger suites pass |
| Tests added | Proven | four tests |
| No agents hosting or tracing change | Proven | diff scope |
| Live speed-up | Unproven | needs deploy; see research note |
