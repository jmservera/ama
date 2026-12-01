# Critique r5 (executed once)

Verdict: approve with conditions, applied.

* Registry entries must stay equal: add a test that `get(id)` equals `tasks()[id]` for every id and that `tasks()` order is unchanged.
* Memo key must include the capability for the case-dependent part and only the case id for the user-scope part, so a different `c` never leaks values across capabilities.
* No caching across requests (registry constants are patched by tests; user scope varies): memo is per listing only.
* Regression guard is count-based (deterministic), not wall-clock: bound `_entry` builds and `withheld_scope_values` calls.
* Claim limits: no live latency claim.
