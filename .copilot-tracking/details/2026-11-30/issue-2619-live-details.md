# Issue 2619 details

Phase 1: in `Consumption._read` subtract `trace_context` from the key comparison only when it is a dict with exactly trace_id and span_id of 32 and 16 lowercase hex characters.
Phase 2: `ModelUnavailable.reason` (default None); `chat.unavailable` copies the envelope reason when in `HOLD_REASONS`; panel adds `Hold reason: <code>.` to the spend-held fallback text and note.
