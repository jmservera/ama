<!-- markdownlint-disable-file -->
# RPI Changes: Priority fallback reliability

## Metadata

* Task ID: priority-fallback-reliability
* Related plan: [.copilot-tracking/plans/2026-12-10/priority-fallback-reliability-plan.md](../../plans/2026-12-10/priority-fallback-reliability-plan.md)
* Implementation date: 2026-12-10

## Execution Status

* Status: Complete
* Declared invocation scope: full plan P03
* Completed scope markers: P03, P03-T01, P03-T02
* All remaining active-plan markers: none
* Status basis: bounded correction and focused validation complete.

## Scope and current state

Full P03 plan implemented. The metadata regression failed before correction
and now passes. Actual-value, free-text and fresh post-model visibility checks
are preserved. No cloud deployment, Git commit/push or full local gate ran.

## Validation

Before correction the nine-test module fails the citation-metadata regression;
failure-part checks and the helper are absent. The role-refresh regression also
exposed an existing raw `workflow_items` citation retaining the former role's
adjustment even though the displayed item had correctly hidden it. This is
tightly coupled to the same response projection and must use the shared
screening rule, not be removed from the test.

## Implementation discovery

P03-T01 now explicitly projects comparison text as well as visible items.
This is an evidence-backed clarification of FR-003, not a change to approval
or ranking behavior. A render-local per-case memo prevents repeated screening
when the same case appears in both lists. No cache crosses the model call.
The known baseline core mypy error must be reported separately.

## Completed Work

### Resolving metadata is separate from case values

P03-T01: [src/core/src/zava_forward/core/ai_tasks.py](../../../src/core/src/zava_forward/core/ai_tasks.py)
provides a shared, current-label-bound static metadata distinction.
[src/core/src/zava_forward/core/store.py](../../../src/core/src/zava_forward/core/store.py)
uses it in validation and fresh response projection, including the workflow
comparison. Reasons and actual values stay screened; raw AI output remains
conservatively screened. Only `reason` or `citation` is persisted as additional
failure detail. No ranking, approval, meter or assistant event shape changed.

[src/core/tests/test_priority_validation_failure.py](../../../src/core/tests/test_priority_validation_failure.py)
adds four focused tests, including private-value, dynamic-prefix, persistence
and role-refresh checks. [src/core/README.md](../../../src/core/README.md)
documents the contract. The existing per-phase scan test also passes.

Validation: 256 tests discovered in the existing Python 3.12 demo image with
candidate source mounted read-only and network disabled; 189 passed, 67
owned-loopback MSSQL tests skipped by their existing opt-in. Ruff and test
formatting pass. Mypy reports only the unchanged baseline unused-ignore error
in `synthetic/device_provision.py`; it does not pass.

### Local evidence and publication limits

P03-T02: [validation record](../../../docs/reference/research/reports/2026-12-10/priority-fallback-reliability/validation.json)
retains successful and adverse validation summaries, explicit SQL skips and
the unchanged baseline type-check failure. Original RPI copies and generated
source/copy hashes accompany the record. Knowledge index and append-only log
link the result without overwriting concurrent policy work.

Changed Python checks, test formatting, JSON validation and whitespace pass.
The installed prose detector is unavailable. Full local gate, new independent
review and hosted CI were not run. These child changes are validated but not
reviewed; the prior latency review does not cover them.

## Business Alignment

None: PRD-2026-AMA48-001 PR-007 advisory-only, citation and human-review
requirements are preserved; no business source requirement is changed.

## Remaining work

No active implementation work remains. Owner manual review is next; live demo
behavior is unchanged until a separately authorized deployment. Ordinary
publication still requires its applicable gates; no full receipt is claimed.
