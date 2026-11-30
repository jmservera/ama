# Critique: issue 2627 plan (single pass, 2026-11-30)

Verdict: Proceed. Findings applied directly.

* C1: a cache keyed only on the last row could miss a row inserted with an earlier `at`. Applied: refetch from the cached cursor inclusive, dedupe by id, and verify with a row count; any mismatch triggers a full reload.
* C2: cached records are shared dicts. Applied: callers stay read-only (checked `reserve_in`, `window_use`, `_permitted_root`); return a list copy.
* C3: validation shape and limits must not change. Applied: each new row passes `_event_shape_valid`; `MAX_EVENTS` check kept on the count; no ZF_ASSIST_* edits.
* C4: the SQL index touches schema. Applied: idempotent `CREATE INDEX` in `migrate`, no data change; classified FULL tier (src change, SQL).
* C5: endpoint caching is unjustified by evidence; excluded, recorded as unproven live until redeploy.
