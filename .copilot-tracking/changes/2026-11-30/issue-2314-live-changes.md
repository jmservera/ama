# Changes: issue #2314

Status: implemented 2026-11-30. 29 infra monitoring tests pass; ruff clean. Tier: focused (no src change). Hosted CI not observed; no push.

* Planned: `infra/tests/test_monitoring_alerts.py` gains `CompiledMainTemplateTests` (compiles main.bicep).
* Evidence note: `docs/reference/research/2026-11-30-issue-2314-alert-runbook-saved-query-evidence.md`.

## Per-criterion table

| Criterion | Status |
| --- | --- |
| Bicep alert rules compile and are covered by an infra test | Proven (compile exit 0, new compiled-main test passes) |
| Each alert has a runbook entry with an owner | Proven in source; owners are proposed roles, appointment is human |
| Saved query by capability and period with unreconciled variance | Proven in source; unproven live (saved query not deployed, estate unchanged) |
| Deployment stays owner-authorized | Proven (nothing deployed) |
