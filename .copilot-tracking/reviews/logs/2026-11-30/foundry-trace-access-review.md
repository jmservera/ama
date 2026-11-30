<!-- markdownlint-disable-file -->
# Review: Foundry trace access

## Executive Summary

The live query repair and Bicep implementation match the approved query-only scope. No functional defect was identified in the changed source. Review execution is Complete; the full-task assessed outcome is Not accepted for publication because the integration receipt and independent exact-head/hosted gates are missing.

## What You May Not Know

The original CLI query now succeeds but contains zero traces. Private ingestion remains unchanged.

## Findings and Proposed Routes

No substantive implementation findings were identified. The missing publication evidence is a stated acceptance limitation, not evidence of a code defect.

## Parent Decision Record

### Current Disposition

Based on RD-001-RD-006: Review execution Complete; full-task outcome Not accepted for publication. P01/P02 are supported by source and live/focused evidence. P03-T01 remains blocked on missing full-gate tools and independent exact-head/hosted gates. No finding corrections are selected.

### Decision History

| Event | Subject | Decision source | Status or value | Final destination | Rationale |
| --- | --- | --- | --- | --- | --- |
| RD-001 | Participation | User end-to-end selection | agent-owned | Review parent | No per-finding questions for ordinary review decisions |
| RD-002 | Walkthrough | Agent | skipped-auto | None | No actionable findings; no acknowledgment question |
| RD-003 | Execution | Agent evidence comparison | Complete | Follow-up | All changed contracts were compared once with source and 119 focused tests |
| RD-004 | Outcome and continuation | Agent | Not accepted for publication | Full-gate prerequisite recovery | Missing full receipt and independent/hosted evidence; no implementation defect established |
| RD-005 | Follow-up selection | Agent | Required in-scope | Commit candidate and attempt full integration gate | Preserve original Review; no new research or code correction needed |
| RD-006 | Gate follow-up and stop | Agent observed command results | Blocked | Restore gate prerequisites, then rerun on final exact head | Candidate 46c9f4f14 committed; original checkout blocked by ignored inputs, clean worktree blocked by missing actionlint after using Azure-installed Bicep. No full receipt; no push |
| RD-007 | Authorized publication and scope extension | User request 2026-11-30 | Accepted, gates retained | Continue in agent-trace-ingestion child before final combined publication | User approved push/PR, then requested proof of actual agent trace emission and Foundry visibility. Child state: .copilot-tracking/rpi-sessions/2026-11-30/foundry-trace-access/agent-trace-ingestion-state.json |

## Validation Evidence

| Check | Status | Evidence and limits |
| --- | --- | --- |
| Original Application Insights query | Passed | Same Owner credentials: previously InsufficientAccessError, now count 0 |
| Live publisher and network settings | Passed | Exact Application Insights-scoped ServicePrincipal grant; query Enabled, ingestion Disabled, local auth disabled, AMPLS modes PrivateOnly |
| Seven focused infrastructure suites | Passed | 119 tests on Python 3.14.4, including compiled query/guard, project scope, role matrix, architecture, network, reproducibility and edge |
| Workflow-scoped Ruff and format | Passed | Isolated E/F/I/B/UP, target py312, line length 100 |
| Main Bicep build/lint and development params | Passed | Compiled without remaining errors; known auth-type schema mismatch has one BCP036 suppression |
| Architecture/reproducibility CLIs | Passed | 29 architecture rows, 20 modules, 12 from-empty steps and 6 canonical dry-run steps |
| Diff whitespace | Passed | No whitespace error |
| Full exact-head integration receipt | Unavailable | Pending committed-candidate run; required interpreter/tools not on PATH |
| Independent exact-head review and hosted CI | Not run | No remote push authorized; direct self-review is not independent review |
| Portal rendering and new trace ingestion | Not run | Not claimed from a zero-row CLI query |

## Risks, Blockers, and Residual Work

P03-T01 remains pending for full validation and publication. Python 3.12 and scanner/workflow tools are missing from PATH. Portal rendering and new trace ingestion are not proven.

## Review Record

### Scope and Evidence

* Task ID: foundry-trace-access
* Date: 2026-11-30
* Review depth: standard, default
* Review execution: Complete
* Scope: full task, distinguishing implemented P01/P02 from pending P03 publication gates.
* Plan: .copilot-tracking/plans/2026-11-30/foundry-trace-access-plan.md
* Critique: .copilot-tracking/reviews/plans/2026-11-30/foundry-trace-access-plan-critique.md
* Changes: .copilot-tracking/changes/2026-11-30/foundry-trace-access-changes.md
* Research: .copilot-tracking/research/2026-11-30/foundry-trace-access-research.md
* Helper use: none; evidence fits one direct context.

### Opening Review State

Compare FR-001-FR-003 and NFR-001-NFR-003 against source, observed Azure reads/queries and focused tests. The parent owns final disposition. No implementation or external changes during Review. Publication evidence is a known gap, not an implementation defect.

### Acceptance and Change Coverage

| Requirement/scope | Evidence | Assessment |
| --- | --- | --- |
| FR-001, P01-T01 | Identical query succeeds after only component public-query change | Met |
| FR-002 | infra/modules/foundry.bicep `telemetryPublisher`; live grant and role matrix/parser | Met |
| FR-003, P02-T01 | `appInsightsConnection`, monitoring query parameter, main guard/forwarding, singleton name and dev example | Met in compiled/source contract; fresh deployment not executed |
| NFR-001 | Only two monitoring query expressions changed; local auth/ingestion and AMPLS unchanged; compiled negative cases | Met |
| NFR-002 | `guid(appInsights.id, project.id, ...)`, metadata from component reference, no retained credential values | Met |
| NFR-003, P03-T01 | Focused checks passed; full receipt and independent/hosted review absent | Not met for publication |
| Implementation-time updates | Runtime-ID name corrected to deployment-time project ID; existing-store/type inventory additions; no source behavior outside approved repair | Consistent |

### Critique and Follow-Up Assessment

Standard critique was Complete/Pass with no findings. Local name/guard corrections preserved the approved authority boundary. The private-query default remains intact except the explicit owner-approved development example. No unrelated follow-up is selected.

Business alignment: no task Requirements cite a BRD/PRD/ADR provision. ADR 0001 is stated as background only; no business-rule, consent or legal approval is changed. No stakeholder note is warranted.

### Reviewer Self-Check

All FR/NFRs, P01/P02 completion claims, P03 remaining work, source changes, inventories, test results, critique state and authority decisions were compared. The record distinguishes implementation correctness from full publication acceptance. Direct review fits one context; no helper or independent review is implied. Review wrote only this record; it ran no validation or source edits.

## Post-Review Gate Follow-Up

The parent committed source and original evidence at `46c9f4f140e162a469b6c143e69038e98dfc3d67`, then attempted `python3 tools/rpi-checks.py --all --base <main-merge-base> --out /tmp/rpi-foundry-20261130-final`. The runner refused ignored inputs in the shared checkout; existing caches were preserved.

A clean detached validation worktree of the same commit was created at `/tmp/ama-foundry-gate-20261130`. The full runner first required a direct Bicep executable. Reusing the already-installed `/home/jmservera/.azure/bin/bicep` through PATH cleared that prerequisite; the next run stopped at `Missing required tool: actionlint`. Trivy, ShellCheck and the required Python 3.12 are also absent from PATH. No gate receipt was produced, no full checks ran, and no source was changed in the validation worktree.

These are post-Review parent actions, not a second review or a changed verdict. Later evidence-only commits preserve the original reviewed source. A full receipt for the final exact head, independent review, push approval and applicable hosted CI remain required.
