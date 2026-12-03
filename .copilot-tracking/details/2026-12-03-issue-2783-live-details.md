<!-- markdownlint-disable-file -->
# Details: demo baseline reset (issue 2783)

## Phase 1: script

* Constants: `ALLOWLIST_CASES`, `RESOURCE_GROUP="ama"`, `BASELINE` (entity, field, value, beat).
* `Api` protocol: `me()`, `case(id)`, `sensors(id)`, `proposals(case_id)`, `reject(proposal_id, revision, note)`, `refresh_read_model()`.
* `HttpApi` (stdlib urllib, cookie header from file), `GuardedApi` (allowlist at the write seam).
* `collect(api)` builds the snapshot; `plan(snapshot, demo_date)` returns `Action` (write) and `Finding` (ok, drift, manual).
* `rollout_in_progress(runner)` with list-only `az`.
* `main(argv)`: dry-run default, `--apply`, `--target demo`, `--check`, `--out`, `--demo-date`, `--prune-retry-events`, `--cookie-file`, `--base-url`.
* Exit codes: 0 baseline met, 1 drift (dry-run/check), 2 refused, 3 applied with manual items left.

## Phase 2-5

Makefile `demo-reset` runs dry-run; `demo-reset APPLY=1` applies. Tests cover guards, allowlist, planner, idempotency, secret hygiene, report.
