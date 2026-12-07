# Critique: issue 2952 plan (one rubber-duck pass)

Verdict: proceed-with-changes.

| Finding | Disposition |
| --- | --- |
| Lock-free dispatch_check race understated | Accepted; change dropped and deferred |
| _cache_lock inversion against uncommitted writers on MSSQL READ COMMITTED | Accepted; confirmed no snapshot isolation; change dropped |
| Catching every ValueError is too broad | Accepted; dedicated AttributionConflict; review-orphan error unchanged |
| Existing tests assert the old chat id | Accepted; tests updated |
| Instrument waits before attributing delay | Deferred; recorded as follow-up |
