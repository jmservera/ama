# Critique: issue 2828 live plan (2026-12-04), one pass

Execution: executed once on the final candidate plan. Verdict: proceed with amendments applied.

* Risk: the live fix cannot be proven on the deployed revision without a deployment; the owner brief allows no production change. Disposition accepted: prove locally with the live model and the production prompt, and state live criteria as unproven until a deployment.
* Risk: the small model may still drop 24 hours on some calls (temperature, drift); the stored-provision replacement still guarantees all three timescales. Accepted: keep the replacement; no loosening of `unsupported_claims`.
* Risk: prompt length near `MAX_INPUT_CHARS`. Applied: include the new request in the budget check and omit it when references are dropped.
* Rejected: appending missing sentences to a draft deterministically (mixed origin, mislabelling risk).
* Rejected: second model call to repair (acceptance requires 1 call).
