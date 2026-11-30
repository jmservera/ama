# Research: issue #2314 alerts, runbook owners and AI usage saved query

Date: 2026-11-30. Disposition: executed. Planning Readiness: Ready.

Finding: the Bicep rules, runbook entries and saved query already exist
(`infra/modules/operationalMonitoring.bicep`, `infra/main.bicep` ledger rules,
`infra/monitoring-runbooks.md`). Compile-level coverage is partial: only the
operationalMonitoring module is compiled by tests; main.bicep (ledger rules,
nested modules) and the saved search are asserted by source text only.
Gap to close: a compile-based infra test over main.bicep.
