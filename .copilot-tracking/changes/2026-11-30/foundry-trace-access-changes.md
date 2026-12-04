<!-- markdownlint-disable-file -->
---
description: Foundry trace-access implementation and verification record
ms.date: 2026-11-30
---
# RPI Changes: Foundry trace access

## Metadata

* Task ID: `foundry-trace-access`
* Related plan: [.copilot-tracking/plans/2026-11-30/foundry-trace-access-plan.md](../../plans/2026-11-30/foundry-trace-access-plan.md)
* Date: 2026-11-30

## Execution Status

* Status: Partial for full plan; P01/P02 complete.
* Remaining markers: P03, P03-T01 full integration/publication evidence.

## Summary

Implementation starts from the Ready plan and Complete/Pass standard critique. Owner approved authenticated public queries only, preserving private ingestion and other backing services.

## Completed Work

### P01-T01: Live query repair

Application Insights public queries are now Enabled. Public ingestion remains Disabled and DisableLocalAuth remains true. The project identity now has Monitoring Metrics Publisher at appi-cutover-test only, with the deterministic role name `814b2fa7-7d50-5035-9e84-1a9efde40842`.

The initial assignment created by this session was replaced by that stable project-resource-ID name after Bicep rejected use of a runtime principal ID in a role name. Only the exact session-created grant was replaced; the query remained successful. No pre-existing assignment was deleted.

The identical `traces | summarize count()` query now succeeds, returning zero. Before the change it returned the exact reported InsufficientAccessError under the same Owner credentials. No user reader grant, workspace mutation or AMPLS change was made.

### P02-T01: Reproducible monitoring configuration

Bicep now declares the project telemetry connection and publisher. The new default-false development query-only parameter has a minLength guard and does not change ingestion or AMPLS modes. The development example explicitly enables this approved query exception; test and pilot examples remain private by default. Existing connection names can be supplied for singleton adoption. Role/network inventories and operator guidance record the behavior and its limits.

The first compile exposed a runtime-principal role-name limitation and a missing guard parameter; both were corrected. The first affected-suite run had four dependent inventory failures (new connection type and existing component reference), now corrected, plus one missing orchestrator distribution. A generic Ruff invocation applied unrelated repository-wide rules; the workflow's isolated rule selection is used instead.

## P03-T01: Validation and publication

All 119 focused infrastructure tests pass: compiled Bicep policy, role matrix, monitoring wiring, architecture inventory, network posture, from-empty reproducibility and edge wiring. Workflow-scoped Ruff and isolated formatting pass; main Bicep build/lint, development parameter build, inventory/reproducibility CLIs and diff whitespace pass.

The missing orchestrator distribution was installed in a session-owned no-pip venv using pip's `--python` support, without changing system Python. Validation ran on Python 3.14.4, not the full gate's required Python 3.12.

Review is Complete with no implementation findings; full-task publication outcome is Not accepted because required integration/independent/hosted evidence is missing. Source and original evidence were committed at `46c9f4f14`. The full gate rejected ignored inputs in the shared checkout; no existing caches were moved or deleted. A clean detached worktree retried the same candidate. Adding the existing Azure-installed Bicep directory to PATH cleared its Bicep prerequisite, then the gate stopped at missing `actionlint`. No full receipt was produced; Python 3.12, Trivy and ShellCheck are also not on PATH.

No branch push or PR creation occurred. No system protections were overridden. The prose detector is unavailable; wording and links are reviewed manually.

## Business Alignment

Owner-requested operational repair. No BRD/PRD requirements or legal/resident approval boundaries are changed. ADR 0001 is background architecture, not approval for this explicit demo-only network exception.

## Remaining Work

P03-T01: Review, full external receipt, and owner-approved publication remain. The live query repair and Bicep implementation are complete.
