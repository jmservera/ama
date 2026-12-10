<!-- markdownlint-disable-file -->
# RPI Changes: Priority fallback demo deployment

## Metadata

* Task ID: priority-fallback-demo-deploy
* Related plan: [.copilot-tracking/plans/2026-12-10/priority-fallback-demo-deploy-plan.md](../../plans/2026-12-10/priority-fallback-demo-deploy-plan.md)
* Implementation date: 2026-12-10

## Execution Status

* Status: Complete
* Declared invocation scope: full P04
* Completed scope markers: P04, P04-T01, P04-T02, P04-T03
* All remaining active-plan markers: none

## Execution Summary

The owner approved this exact demo deployment after the local correction.
All four hashes match the tested candidate; independent review passed.
Build from an isolated base-plus-candidate snapshot, preserving all Git staging.

## Validation

Reuse 189 passing focused tests and 67 explicit opt-in SQL skips. Ruff/format
pass; mypy retains the unchanged baseline error. Full gate not run. Hosted CI
is unrun for this unpublished candidate. Live health and the changed diagnostic
contract passed; the sample was an explanation-screening fallback, not an AI
success. No live success-rate improvement is established.

## Business Alignment

None: operational deployment only.

## Completed Work

### Hash-bound image and independent review

P04-T01: isolated base-plus-candidate image built. The exact newly installed
wheel also passes 189 tests, with 67 explicit opt-in SQL skips; original
output retained. Independent review passed, verified all four hashes against
working/staged bytes and exercised memory-only privacy/visibility probes.
Original review response and its validation limits are retained unchanged.
The image carries a dirty build marker; the existing API commit parser reports
`unknown` for this intentionally uncommitted source, so digest plus snapshot
hashes, not a false clean commit claim, bind the deployment.

### Digest rollout with restored registry controls

P04-T02: published digest
`sha256:50289a31669277839172209afa414c9a9f49b25818bdbeb173159d87eb7d1996`.
The registry readback matches Disabled public access, default Deny, exports
disabled and no IP rules. Only API image and revision suffix changed; the
normalized template and collector are unchanged. The first proposed suffix
exceeded Azure's combined 54-character limit and was rejected before resource
change; the shortened suffix succeeded. Rejected attempts remain recorded.

### Authenticated smoke and owner handoff

P04-T03: `ca-cutover-test-demo-api--priority-fb-78d71f8fb223` is Healthy/Running,
100 percent traffic. Health 200 and protected-route 401 match baseline;
authenticated identity and priority endpoints returned 200. One priority run
took 56.316 seconds and returned five cited rule items with
`withheld_value` / `reason`. This verifies the new diagnostic contract; it does
not prove that all intermittent fallbacks are resolved. No proposal review
action was taken. Owner manual testing is next.

## Remaining Work

No deployment work remains. Owner testing is pending. Further explanation
screening investigation is separate follow-up, not hidden by the metadata fix.
No Git commit, push or staging mutation occurred.
