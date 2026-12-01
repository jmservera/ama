# Review r7 (executed once)

Outcome: conformant with stated limits. Boundary: working tree against `d6961470ab`.

* Equivalence: the indexed scope values equal a verbatim copy of the old scan for staff and contractor users, including a substring case (test). Newline separator cannot occur in normalised values.
* Freshness: the index lives in the per-listing memo only; other callers compute it on demand, so behaviour outside the listing is unchanged.
* Fail-closed: the index is built from the same `store.cases`; scoped cases are skipped as before; no value is dropped that was previously withheld.
* Telemetry: five span-only names in the closed vocabulary; no meter instrument, no event field; `sensor_consumer.py` untouched.
* Hygiene: no private data, no secrets, no Azure change, no push.
* Open items routed later: live deploy and re-measure (live criterion unproven); `withheld_case_values` computed twice per case (follow-up).
