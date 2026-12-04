# Issue 2164 live research (2026-12-01)

Disposition: executed. Planning Readiness: Ready.

Issue #2164 asks: decide whether roster-bound Entra staff inherit roster scope (done, 6a03928ccb / #2274); tests for view_only with an eligible role and scope bypass (done in assistants and sensor drafts, see docs/reference/research/issue-2164-*.md).

Fresh finding: `identity.verified` consumers on core write paths do not refuse `view_only` principals themselves: `ResidentDecisionMixin.resident_recorder`, `bulk_edits._fresh_actor` and `forms._actor`. Only the API server POST guard (server.py:1985) blocks view_only, whereas `assistants.authorize`, `_authorize_challenge_staff` and `sensor_review_draft._gate` refuse it in core. Gap is defense in depth, same class as #2164.

Plan: add the refusal in those three actors with one regression test each of the failing kind. Live proof: a view_only/restricted-roster probe needs a live roster edit; excluded for the demo (unproven).
