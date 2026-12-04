# Issue 2739 critique (single pass)

Verdict: Proceed with changes.

* C1 Raising the cap to 64 vs reordering attributes: reordering is fragile; the cap is bounded. Accepted cap, applied.
* C2 Test fixture lacked production limits, so a limit-only test would not catch a regression: applied (fixture uses the constant).
* C3 Deploying the branch to prove live: rejected; unmerged image on the demo breaks provenance and is a production change.
* C4 `zf.model.kind none` downgrade is tightly coupled to the symptom (agent span said no model): included.
* C5 Gap-check is no-model by design; verify in App Insights only that identity is present (it is: it is not content-bearing).
