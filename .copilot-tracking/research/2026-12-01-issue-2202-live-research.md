# Research: issue 2202 (2026-12-01)

Disposition: executed. Planning Readiness: Ready.

Unticked criteria: (1) Revisions Running/Healthy; hardening enforced with rollback noted; agents difference explained; (2) owner demo checks on deployed hosts.
Prior proof (docs/reference/research/issue-2202-live-2026-11-30-r2.md) shows the rollback is "noted, not exercised" by hand: the preflight record names the active revision but not the revision to roll back to.
Gap in code: tools/demo_preflight.py check_revisions lists only active revisions; the rollback target (latest inactive revision) is not recorded in the preflight record.
Smallest change: add "rollback target <revision>" (name only) to the revisions detail, with a regression test. Read-only az verbs only; drills not performed.
