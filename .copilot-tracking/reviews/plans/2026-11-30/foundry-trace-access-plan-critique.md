<!-- markdownlint-disable-file -->
# RPI Plan Critique: Foundry trace access

## Metadata

* Task ID: foundry-trace-access
* Critique date: 2026-11-30
* Plan: .copilot-tracking/plans/2026-11-30/foundry-trace-access-plan.md
* Critique execution: Complete
* Critique depth: standard
* Depth provenance: first-task default
* Critique type: initial

## Inputs and Criterion Boundary

Supplied plan P01-P03, FR-001-FR-003, NFR-001-NFR-003; research C1-C2 and W1-W4; existing Bicep, role parser, compiled policy assertions and network inventory. Owner approved query-only public monitoring. No new sources or Azure writes during critique.

## Lens Assessments

| Lens | Scope | Reasoning effort and source | Status | Candidates |
| --- | --- | --- | --- | --- |
| Coverage | All requirements and tasks | direct | Complete | 0 adopted; requirements mapped to P01-P03 |
| Evidence | Research/source basis | direct | Complete | 0 adopted; query/RBAC distinction matches source and live probes |
| Executability | Dependencies, validation and singleton adoption | direct | Complete | 0 adopted; connection name adoption and dependent test inputs covered |
| Risk | Networking, RBAC and publication boundary | direct | Complete | 0 adopted; explicit query-only approval; private ingestion retained |

## Coverage Assessment

FR-001 and NFR-001 are covered by the identical live aggregate query and retained network settings. FR-002/FR-003 and NFR-002 are covered by scoped publisher, deterministic naming and singleton configuration. NFR-003 is covered by targeted compiled/role tests, original Review, commit and full external gate before publication.

## Verdict

Pass. No Critical, High, Medium or Low actionable finding was established against the supplied boundary.

## Findings

None.

## Strengths and Residual Risk

The plan avoids redundant reader grants and does not interpret ingestion identity as query-user identity. Existing connection adoption is explicit. The owner-approved exception is query-only. Zero traces and unverified ingestion remain disclosed instead of being treated as query-repair failure.

## Questions or Blocking Evidence Gaps

None for implementing the scoped repair.

## Limitations

This direct assessment is not independent exact-head implementation review or a full-gate receipt. It does not prove live ingestion, portal rendering or future deployment success. Direct assessment was used because all supplied evidence fits one review context.

## Recommended Next Action

Automatic parent may start Implement. No additional user decision is required for the authorized live repair.
