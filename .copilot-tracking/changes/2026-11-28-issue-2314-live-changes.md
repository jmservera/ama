# Changes: issue 2314 (Refs #2314, #146)

Tier: FULL classification (infra Bicep change); `rpi-checks.py --all` was not run, the coordinator runs gates. Local checks: `az bicep build` of both templates (ok), 34 targeted monitoring tests (ok), ruff check (ok), full `infra/tests` discovery 781 tests with 3 errors unrelated to this change (a stray discovery import `test_container_hosting_144`, and two tests needing installed local API/proof packages in this worktree: `test_pipeline` smoke, `test_private_cutover_proof`); not re-run on the base.

## Files

* `infra/live-receiver-job.bicep`, `infra/live-simulator-job.bicep`: failed-execution alert now defaults to existing action group `ag-cutover-test-ops` via `failureAlertActionGroupName`; `failureAlertActionGroupId` still overrides; empty name and id creates no rule.
* `infra/tests/test_monitoring_alert_coverage.py`: asserts the new condition and default.
* `infra/monitoring-runbooks.md`: job-live-receiver and job-live-simulator entries describe the default.

## Per-criterion result

| Criterion | Result | Evidence |
| --- | --- | --- |
| Bicep alert rules compile and are covered by an infra test | Proven for source | `az bicep build` ok for both changed templates; targeted tests pass (34). Rules in `operationalMonitoring.bicep` and `main.bicep` are covered by existing tests |
| Each alert has a runbook entry with an owner | Proven in source for rules defined in Bicep (tests assert owner and anchor); unproven for live ad-hoc jobs `job-184-bodyscan`, `job-tmp-2244r26-long` (no rule, no Bicep) and for a named person (human decision) | research note |
| Saved query shows AI usage by capability and period with unreconciled variance visible | Query proven live (7 days: chat-case-conversation, 2026-11, 476 calls, cost Unknown, variance Unreconciled, not zero); saved search not installed in the live workspace, unproven as deployed | research note |
| Deployment to Azure stays an owner-authorized action | Proven by source: this change deploys nothing; no Azure write was made | no resource created, nothing to delete |

Evidence note: [research](../research/2026-11-28-issue-2314-live-research.md).
