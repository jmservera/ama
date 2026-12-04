# Issue 2619 plan critique (executed once)

Verdict: proceed with changes applied.

* Finding 1: accepting any extra `trace_context` would weaken the strict schema. Applied: allow it on every kind but require exactly trace_id (32 hex) and span_id (16 hex) strings.
* Finding 2: the reason shown to users must not be free text from the envelope. Applied: allowlist of known DispatchHeld reasons in the chat adapter; anything else stays generic spend-held with no reason.
* Finding 3: tokenomics `_read_port_events` has its own looser check (no shape check), so no change needed there; confirmed by reading.
* Finding 4: deleting or rewriting the live offending row is rejected (append-only ledger, reconciliation).
* Finding 5: do not touch ZF_ASSIST limits or tracing; the fix only changes the validator.
