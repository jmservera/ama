---
title: Issue 470 live changes (2026-12-01)
ms.date: 2026-12-01
---

Tier FOCUSED (tooling only, no `src/`). `rpi-checks.py --all` not run. No Azure resource, browser flow or credential used.

Changes:

* `tools/rpi-gate-timing.py`: `render_markdown` adds a per-group median wall table (before, after, delta) for a COMPARABLE report.
* `tools/test_rpi_gate_timing.py`: markdown test asserts the group table.

## Per-criterion status

| Criterion | Status | Evidence |
| --- | --- | --- |
| 1 `--changed` selects groups, records scope | Proven (ticked, unchanged) | Issue checkbox; existing tests |
| 2 `--verify-receipt` rejects partial | Proven (ticked, unchanged) | Issue checkbox; existing tests |
| 3 `--jobs` parallel within limits | Proven (ticked, unchanged) | Issue checkbox; existing tests |
| 4 Measured full-run before/after in PR | Unproven | Needs two passed local full receipts per arm on one head; running `--all` is forbidden here. Hosted CI figures (1400-1840 s to 420-520 s) are not local full runs. This change only improves the PR table. |
| 5 Tests for selection and receipt scope | Proven (ticked, unchanged) | Issue checkbox; existing tests |

Validation: `python3 -m unittest tools.test_rpi_gate_timing` 32 tests OK; `ruff check` and `ruff format --isolated --line-length 100 --check` clean on both files. Hosted CI and human approval not observed.
