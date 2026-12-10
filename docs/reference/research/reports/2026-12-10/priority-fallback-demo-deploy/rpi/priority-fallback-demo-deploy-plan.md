<!-- markdownlint-disable-file -->
# RPI Plan: Priority fallback demo deployment

## Task Metadata

* Task ID: priority-fallback-demo-deploy
* Task slug: priority-fallback-demo-deploy
* Plan date: 2026-12-10

## Executive Summary

Deploy the hash-verified, locally tested fallback correction to the same
synthetic demo under the owner's named exception. Keep all Git staging intact
and make no commit or push. Build an isolated source snapshot so unrelated
staged work cannot enter the image.

### What You May Not Know

The candidate is uncommitted; record its base commit and exact source hashes
and label the build as dirty, rather than claiming it equals the base commit.
The earlier latency image is the rollback image.

## Phase Checklist

P04 changes only the demo API image and revision suffix; registry controls
return to their captured state. No source connections change.

<!-- rpi:phase id=P04 -->
### [x] P04: Publish and verify the named synthetic-demo candidate

Goals: Make the tested correction available for owner testing without Git push.

<!-- rpi:task id=P04-T01 -->
#### [x] P04-T01: Bind approval, review and isolated image

Goals: The built candidate matches the tested files and has independent review.

Requirements: FR-004, NFR-005.

Details: Reuse the 189 passing focused tests and explicit 67 SQL skips only
after all four candidate hashes match. Require the independent bounded review
to finish without unresolved blockers before publication. Build from the base
source tree with only the candidate source/readme overlaid. Test ownership
remains in the preceding correction; remove no tests and add none.

References: [validation](../../../docs/reference/research/reports/2026-12-10/priority-fallback-reliability/validation.json),
[src/api/Dockerfile](../../../src/api/Dockerfile).

Dependencies: completed fallback correction.

<!-- rpi:task id=P04-T02 -->
#### [x] P04-T02: Publish and roll the exact image

Goals: The demo runs the reviewed digest and registry controls are restored.

Requirements: FR-004, NFR-005.

Details: Capture rollback revision/image and normalized template. Publish in
the previously authorized single-IP, default-Deny registry window, restoring
exports/public access/IP rules in a finally block and checking readback.
Refuse a concurrent revision change. Update only the API image and revision
suffix; verify the collector and normalized template are unchanged.

References: [demo exception](../../../src/README.md#demo-only-quick-fix-exception),
[previous publisher evidence](../../../docs/reference/research/reports/2026-12-10/priority-suggestion-latency/registry-publish.json).

Dependencies: P04-T01.

<!-- rpi:task id=P04-T03 -->
#### [x] P04-T03: Smoke test and retain rollout evidence

Goals: The healthy revision serves the changed priority contract.

Requirements: FR-004, NFR-005.

Details: Require Healthy/Running and 100 percent traffic; unauthenticated
health 200 and protected routes 401 match baseline. Authenticate using only
the previously authorized credential files at runtime, never logging values,
and verify a priority invocation's new finite diagnostic contract. Do not
accept/edit/reject a proposal. Roll back on failed health/behavior checks,
unless another deployment intervened. Retain original review and rollout
records, approval, hashes and adverse results. Remove owned temporary helpers.

References: [previous healthy smoke](../../../docs/reference/research/reports/2026-12-10/priority-suggestion-latency/deployment-live.json).

Dependencies: P04-T02.

Dependencies: owner request and matching tested snapshot.

Changes in the map: demo API revision and restored registry publishing controls.

## User Decisions and Requirements

* Owner: "deploy it so that I can test it", following the explicit no-full-gate
  and no-push direction for this synthetic demo workstream.
* Reuse the approved temporary registry publishing method for this candidate.
* No source change, commit, stage mutation, Git push, PR or production target.

## Planning Readiness and Next Step

Ready for implementation; publishing waits for the independent review.
Research is satisfied by the correction's research and the verified current
demo/registry state. No repeated broad investigation is needed.

## Functional Requirements

* FR-004: Deploy exactly the tested correction and verify health/changed behavior,
  retaining the previous image for guarded rollback.

## Non-Functional Requirements

* NFR-005: Synthetic demo only; owner override, no full local gate or receipt.
  Preserve security/consent controls, all unrelated work and credentials.
  Hosted CI is unrun because there is no pushed candidate/PR; ordinary delivery
  remains deferred to owner review and applicable checks.

## Critique Disposition

Skipped by child-task default. The separate independent code review remains
required and is not waived by this setting.

## Risks and Open Questions

Live SQL and model output are not proven by local fixtures. The temporary
registry window is bounded and restored; no changes to resident/SQL services.
No BRD/PRD/ADR requirement is changed by this operational deployment.

## Follow-Up Items

Owner testing and ordinary Git/PR validation remain outside this deployment.
