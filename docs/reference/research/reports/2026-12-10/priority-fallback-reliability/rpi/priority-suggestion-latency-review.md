# Review: Priority suggestion latency

## Executive Summary

Review execution: Complete. Assessed outcome: Residual work. Full P01/P02 artifact reconciliation, standard depth.
The existing independent four-file review supplies the code assessment; this
record compares the approved plan with deployment, timing and UI evidence.
The approved demo deployment and measured improvement are supported. Git
publication and owner manual approval are not part of this acceptance.

## What You May Not Know

The full local gate and hosted CI did not run for this unpublished demo
exception. One live model response safely fell back on `withheld_value`
validation; two other responses passed AI and citation validation.

## Findings and Proposed Routes

No substantive defects identified in the assessed candidate. Original review
limitations remain: no mid-model withheld-value mutation test, and no local
SQL persistence exercise. Live tests now exercise SQL and model behavior, but
do not establish exhaustive persistence or privacy coverage.

## Parent Decision Record

### Current Disposition

Based on RD-001 through RD-006. Final execution: Complete. Final outcome:
Residual work. Accept the demo-only deployment and measured improvement;
retain owner manual review before any push. No accepted required finding
remains in this candidate. Optional additional latency work is unselected.

RD-007 and RD-008 track a subsequent owner-requested local correction, not a
new review of that correction. Its tests pass with recorded skips and a
baseline type-check failure. These child changes are validated but not reviewed
or deployed; original latency assessment and deployment evidence are unchanged.

### Decision History

| Event | Subject | Decision source | Status or value | Rationale |
| --- | --- | --- | --- | --- |
| RD-001 | Participation | Automatic RPI session | agent-owned | Confirmed end-to-end request; manual owner check remains required before Git push. |
| RD-002 | Walkthrough | Agent | skipped-auto | No actionable findings requiring a user decision. |
| RD-003 | Execution | Agent | Complete | P01/P02 evidence and material plan update compared. |
| RD-004 | Outcome | Agent | Residual work | Demo acceptance supported; full local gate and hosted CI unrun, ordinary publication not accepted. |
| RD-005 | Continuation | Agent | Complete demo-only session | No required in-scope follow-up; wait for owner's manual check before any publication. |
| RD-006 | Optional latency work | Agent | unselected | Privacy view work and SQL lock waits remain; distinct future task, not a defect in the bounded optimization. |
| RD-007 | New owner-requested follow-up | User | selected | "Try to find out what's happening and then fix it": child priority-fallback-reliability investigates intermittent withheld_value validation. Prior latency review and original adverse evidence remain unchanged; no Git push authorized. |
| RD-008 | Child local acceptance | Agent | complete, Review skipped | priority-fallback-reliability fixes the proven metadata collision and fresh workflow comparison projection. 189 tests pass, 67 opt-in MSSQL skips; Ruff/format pass and only the unchanged baseline mypy failure remains. Original child evidence retained under docs/reference/research/reports/2026-12-10/priority-fallback-reliability/. No new review, deployment, commit or Git push; owner manual review next. |

## Validation Evidence

| Check | Status | Evidence or limitation |
| --- | --- | --- |
| Five targeted suites | Passed | 99 tests locally and 99 inside actual Python 3.12 image. |
| Ruff, new-test formatting, whitespace | Passed | Recorded implementation checks. |
| Core mypy | Failed, baseline reproduced | Unchanged unused ignore in synthetic/device_provision.py:127. |
| Independent scoped code review | Passed | independent-review-original.json preserves original Pass and test gaps. |
| Registry restoration | Passed | registry-publish.json: exact original controls restored; fresh ARM read confirmed. |
| Initial smoke | Failed, harness expectation | deployment.json retains healthy revision, incorrect public /livez expectation and successful rollback. |
| Corrected deployment | Passed | deployment-live.json: Healthy/Running, 100 percent traffic, normalized template invariant unchanged. |
| Authentication harness | Initial failures, then passed | Failed attempts retained; waiting for actual Sign in form and using browser-origin fetch resolved harness issues. |
| Fresh AI runs | Passed | live-timing-browser.json: 42.002 s; live-timing-public-confirmation.json: 29.452 s; five validated cited items each. |
| Intervening public run | AI assertion failed safely | live-timing-public.json: 35.025 s, source template, withheld_value; no guard bypass. |
| Public UI | Passed | Five cited rows in response order, Written by AI, human Accept enabled but not clicked. |
| New trace stages | Passed | live-traces.json: all five stages on all three new traces. |
| Full local gate | Skipped | Explicit named synthetic-demo exception; not a full release receipt. |
| Hosted CI | Not run | Candidate is unpublished; no remote branch or PR. |
| Owner manual check | Pending | Human-owned; required before push. |

## Risks, Blockers, and Residual Work

No remaining active P01/P02 item. Owner manual review precedes Git publication.
Additional latency reduction is outside this candidate. No production or
general release claim is assessed. Individual timing samples are not a
statistical performance guarantee. A rules fallback remains possible.

## Review Record

### Scope and Evidence

* Task: `priority-suggestion-latency`; date: 2026-12-10.
* Scope: P01/P02, FR-001, NFR-001 and NFR-002.
* Depth: standard, default. No new helper or repeated code review.
* Candidate: `a98fb372fe440919948b35d4851c3bf1004e6532`.
* Plan: .copilot-tracking/plans/2026-12-10/priority-suggestion-latency-plan.md.
* Critique: .copilot-tracking/reviews/plans/2026-12-10/priority-suggestion-latency-plan-critique.md.
* Changes: .copilot-tracking/changes/2026-12-10/priority-suggestion-latency-changes.md.
* Evidence root: docs/reference/research/reports/2026-12-10/priority-suggestion-latency.
* Independent code assessment: independent-review-original.json, four named candidate files; original Pass with explicit test limits.

### Opening Review State

* Goal: reconcile the scoped implementation with approved exception and live evidence.
* Readiness: both plan markers complete, independent code assessment retained, authenticated AI and UI checks complete.
* Boundary: source behavior as independently assessed, targeted checks, rollout invariants, privacy-safe timings and no-push requirement.
* Authority: parent writes this review and records final routes; no source or phase-artifact mutation.
* Initial blockers: none for the approved demo-only scope.

### Acceptance and Change Coverage

| Requirement or scope | Evidence | Assessment |
| --- | --- | --- |
| P01-T01, FR-001 | Independent four-file assessment; store.py ai_priority and _rec_view; targeted tests and unchanged model input token count | Met within assessed behavior; no ranking, review or fallback algorithm change. |
| P01-T01, NFR-001 | Separate phase-snapshot tests; telemetry spans and live-traces.json | Met; separate preparation/publication scans and fixed metadata stages. |
| P02-T01 | Local commit, immutable digest, registry-publish.json, deployment-live.json, live timing records | Met for approved demo-only scope. |
| NFR-002 | deployment-approval.json, current branch and remote lookup, live revision | Met; no Git push, API image-only deployment, human review remains pending. |
| Material plan update | Explicit owner request and documented demo-only exception | Justified for this target only; full local gate not represented as passed. |
| Adverse results | Original critique, rollback and auth/fallback records | Preserved, not rewritten as success. |

### Critique and Follow-Up Assessment

PC-001 originally required correct evidence/commit/gate ordering. The plan
first corrected that sequence; the later owner-approved exception explicitly
waived the full gate for this deployment. The original Revise verdict is
retained. Targeted checks, independent scoped assessment and rollback remained.
No cited BRD, PRD or ADR requirement changed.

The plan's remaining-latency follow-up is outside this candidate: live stages
now identify preparation around 7.3 s and response-view work around 13.1 s on
the latest AI run. Agent invocation was 6.45 s. A future task can use this
evidence; the parent does not select optional work or widen the current scope.

### Reviewer Self-Check

* [x] All supplied requirements, markers, material update, critique disposition, validation and follow-up assessed.
* [x] No unsupported defect inferred from missing coverage; zero Critical, High, Medium or Low findings.
* [x] Execution, outcome, validation limits and route decisions remain separate.
* [x] No new code review dispatched; existing independent result retained with its limits.
* [x] Review wrote only this record; evidence creation and retention are parent-owned.
* [x] No publication approval or completed human review implied.
