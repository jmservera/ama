# Review: issue 2956 (one pass)

Execution: once. Outcome: conformant with open follow-ups. Boundary: working-tree diff of the five changed files.

* Semantics: both `dispatch_check` branches use the same `_dispatch_hold`; the alert event is still written only under the lock. The `reserved` lookup (`StopIteration`) and `_fetch` capacity/evidence `DispatchHeld` behave as before.
* Race: a writer committing between the lock-free read and the network call is not seen; the old check released the lock before the network too.
* Cost: each dispatch now reads the whole partition uncached (about 0.1 s at 32,000 rows locally) instead of using the incremental cache.
* Open follow-ups (ranked): 1) deploy to the demo and measure `zf.db.lock_wait_ms` on `db.transaction` spans for the quality-evidence path (needs a deploy); 2) if the uncached read costs more than the wait on a live run, read only the rows for the reservation's budgets; 3) move the post-model ledger `complete` wait under the same instrumentation.
