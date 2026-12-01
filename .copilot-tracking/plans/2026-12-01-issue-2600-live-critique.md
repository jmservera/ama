# Critique: issue 2600 live plan (2026-12-01, executed once)

Verdict: proceed with changes.

* Risk: honouring the owner override at publish could be read as weakening the suspension control. Disposition: accepted narrowly. The override is already owner-directed (2026-11-23), demo-profile only, and lifts the hold at dispatch; publishing at the same boundary is the same decision. The epoch check, record visibility and non-demo behaviour stay unchanged and are tested.
* Risk: writing more release rows. Disposition: rejected; valid records exist and a rewrite would supersede them with unprovenanced approvals.
* Risk: claiming live proof of the fix. Disposition: the fix cannot be deployed by this worker (gate rule), so criteria depending on it are reported unproven live.
* Role: do not widen the registry; evidence above.
