# Review: issue 2952

Execution: one review, self-assessed against the diff. Outcome: conformant for C4-C6; C2 and C3 remain open and are routed to follow-ups.

* The strict ledger check is unchanged; only the publish path is tolerant, and only for AttributionConflict. review-orphan mismatch and DispatchHeld paths are unchanged.
* A catch of AttributionConflict inside a chat transaction does not abort it, because the ledger write is skipped, not half-applied.
* Legacy chat:{tid}:{seq} rows cannot collide with the new id.
* Residual: the live trigger for the 400 and the latency cause remain unverified on live MSSQL.

Follow-ups, ranked: 1 lock-wait instrumentation in assistants.transaction; 2 evaluate dispatch_check on a read connection with MSSQL snapshot isolation; 3 redeploy and re-measure the law chat.
