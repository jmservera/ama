<!-- markdownlint-disable-file -->
# Changes: demo baseline reset (issue 2783)

Status: implementation complete; tier focused (no `src/` change). Plan: [plan](../plans/2026-12-03-issue-2783-live-plan.instructions.md).

Note: at the `implement-start` witness the source tree was already dirty because `scripts/demo/demo_session.py` (the Playwright sign-in helper used by the read-only research survey) pre-dated it.

## Files

* `scripts/demo/reset_demo_baseline.py`: pure planner, injectable API client, guards, report, CLI.
* `scripts/demo/demo_session.py`: Playwright sign-in that saves a 0600 cookie file.
* `scripts/demo/test_reset_demo_baseline.py`: 12 unit tests with a fake API.
* `scripts/demo/README.md`, `Makefile` (`demo-reset`).
* `tools/demo_consent_mix.py`, `tools/test_demo_consent_mix.py`: backward-compatible `--window-days`.
* `docs/reference/research/issue-2783-demo-baseline-reset-live-2026-12-03.md`, index and log.

## Validation

* `python3 -m unittest scripts/demo/test_reset_demo_baseline.py`: 12 OK. `tools/test_demo_consent_mix.py`: 8 OK.
* `ruff check`, `ruff format --isolated --line-length 100 --check`, `mypy --strict` on the script: clean.
* Live read-only dry run (exit 1, drift reported, no writes). `--apply` not run (coordinator). No `rpi-checks.py` run; hosted CI not observed.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| Dry-run default, `--apply`, `--target demo` | Proven (unit, live dry run) |
| Refuse unless profile demo and resource group ama; no rollout in progress | Proven (unit; live guard passed) |
| Allowlist abort | Proven (unit) |
| before.json snapshot, after.json, report | Proven (unit) |
| Idempotent | Proven with fake; unproven live |
| Reject rehearsal artifacts with reason `demo reset` | Proven with fake; live apply unproven |
| Expire rehearsal artifacts | Unproven (no API route) |
| Reset ZF-2025-0031 | Partial: proposals fixable; documents, owner, waiting on are manual |
| Uncheck ZF-2025-0029 choices | Unproven (manual, resident app) |
| Consent mix and expiry after 14 Dec | Unproven (manual via `demo_consent_mix.py --window-days`) |
| `--prune-retry-events` | Proven as a no-op note |
| Refresh wow read model | Unproven (#2785 endpoint absent) |
| `--check`, exit codes, secret-free output | Proven (unit) |

Detail: [research note](../../docs/reference/research/issue-2783-demo-baseline-reset-live-2026-12-03.md).
