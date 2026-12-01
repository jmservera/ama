# Critique r7 (one pass, final candidate plan)

Verdict: approve with conditions, all applied directly.

* Equivalence: the new substring test must equal `any(nv in vis ...)`. Normalised values contain only single spaces (whitespace is split and rejoined), so a newline separator cannot create a false match. Condition: prove with a test against a verbatim copy of the old algorithm, including a substring case and a contractor.
* Staleness: the index must not outlive a listing. Condition: hold it in the per-listing memo only; no module cache.
* Fail-closed: any missing case in the index must only add withheld values, never remove. The index is computed from `store.cases` exactly as before; scoped cases are skipped as before.
* Telemetry: names stay in the closed `StageName` set; one test asserts invalid names still raise; no new attributes.
* Test must fail before the fix: bound top-level `_collect_case_strings` scans (2,484 before, 460 after) and require one `out_of_scope_values` call.
* Cloned test cases must be present in `store.cases`, else the old code path is not exercised.
* Tier FULL (src change); the coordinator runs the gate; `rpi-checks.py --all` not run.
