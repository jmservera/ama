# Changes: issue 2785 (2026-12-03)

Tier: FULL basis (src change); the coordinator runs the full gate. Plan steps 1 to 5 done.

## Files

* src/core/src/zava_forward/core/insights.py: `SYNTHETIC_GRANT_GBP`, `grant_blocked`, `stats()["grant_blocked"]`.
* src/api/src/zava_forward/api/web/app.js: Overview card.
* src/core/tests/test_grant_blocked.py (new), src/core/tests/test_generated_dataset.py: tests.
* docs/reference/research/issue-2785-grant-blocked-figure-2026-12-03.md, README.md index, log.md.

## Validation

core tests (18) pass; ruff clean on touched files; mypy shows the same 13 pre-existing errors (none in insights.py); accessibility baseline and content standard (50) pass; API tests ui_support, role_matrix, tokenomics_api_100, list_export_inventory (44) pass. Web-design-guidelines source was not fetched; card uses existing card, heading and muted patterns only.

## Per-criterion table

| Criterion | Status |
|---|---|
| Figure defined | Proven |
| Smallest tile added | Proven |
| Deterministic | Proven |
| Includes ZF-2025-0031 | Proven on seed; live not read |
| Labelled synthetic | Proven |
| Visible on live demo | Unproven (not deployed) |
| Browser screenshot | Unproven |
| 2781 baseline dependency | Unproven (spec absent) |
