# Critique: issue 2956 plan (one self-review pass, final candidate)

Verdict: proceed-with-changes. Execution: once.

| Finding | Disposition |
| --- | --- |
| Cached `_read` on a lock-free connection can invert `_cache_lock` against an uncommitted MSSQL writer (2952 critique) | Accepted; fast path uses an uncached `_fetch`, never `_cache_lock` |
| A hold decided on the lock-free read could skip the alert event | Accepted; any hold repeats the full check inside `transaction()`, which writes the alert and raises |
| Race between lock-free read and network call | Accepted as unchanged: the current check releases the lock before the network call |
| Ports without `reading` (test doubles) | Accepted; fall back to the existing transaction path |
| Capacity or invalid-evidence `DispatchHeld` from `_fetch` | Accepted; raised on the fast path exactly as today, no alert written today either |
| Lock-wait attribute needs the closed telemetry vocabulary | Accepted; add `lock_wait_ms` count annotation |
| Live under-10 s proof | Unprovable for the demo without a production deploy; recorded as unproven |
