---
title: Issue 2783 changes
ms.date: 2026-12-04
---

## Changes

* `scripts/demo/reset_demo_baseline.py`: `ScaledToZero` accepted as a healthy running state in `rollout_in_progress`.
* `scripts/demo/test_reset_demo_baseline.py`: `test_an_idle_scaled_to_zero_revision_is_not_a_rollout`.
* `docs/reference/research/2026-12-04-issue-2783-demo-baseline-reset-live.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Divergence

The two-line source fix and its test were edited before this record was persisted (the defect surfaced during live research); the `implement-start` witness therefore follows the edit. No `src/` change; tier focused; `rpi-checks.py --all` not run. Validation: 26 unit tests pass; ruff format and check clean.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| Dry-run default | Proven |
| `--apply` writes | Proven (0 writes needed); reject path unit-only |
| `--target demo` required | Proven |
| Refuse unless profile demo and rg `ama` | Proven |
| Allowlist abort | Proven (unit) |
| `before.json` snapshot | Proven |
| Idempotent | Proven live (two applies, 0 actions) |
| No rollout in progress | Proven; ScaledToZero defect fixed |
| Reject rehearsal artifacts, reason `demo reset` | Unit only; nothing to reject live |
| Expire rehearsal artifacts | Unproven: no API route |
| Reset ZF-2025-0031 | Proven as state read; files and owner repair are manual (no API) |
| Uncheck ZF-2025-0029 choices | Proven as state read; no API to change |
| Sensor consent mix | Proven as state read (10/10) |
| Consent expiry after 14 Dec | Proven from the 04:59 UTC SQL record (2029-01-01); not re-read |
| `--prune-retry-events` | No-op by design (append-only ledger) |
| Refresh wow read model | Unproven: #2785 open |
| Check, after.json, report.md | Proven |
| `make demo-reset` | Proven live |
