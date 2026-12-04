# Issue 2619 live research (2026-11-30)

Research disposition: executed. Planning Readiness: Ready.

## Live evidence (throwaway job job-tmp-2619-diag, api image 9a798ddb3, user-assigned identity, read-only SQL)

* The orchestrator image (e3b290bf) predates `ai_consumption`, so the diagnostic ran on the live api image.
* Partition `ai-consumption` holds 3674 rows (limit 10000), so `meter-capacity-reached` is excluded. Total `assistant_events` 41343 rows over many partitions.
* Kinds: alert 1478, price 110, authority 99, reserved 667, completed 662, output 658.
* Exactly one row fails the shape check in `Consumption._read`: the newest row (index 3673), an `alert` (reason authority-unknown) with an extra key `trace_context`; no key missing.
* `Assistants.event()` (assistants.py) adds `trace_context` (trace_id, span_id) when telemetry correlation exists; `_read` allows only the declared fields, so it raises `DispatchHeld("meter-evidence-invalid")` on every later reserve. Chat maps `financial-held` with a reason outside BUDGET_HOLDS to `spend-held`.
* The ledger is append-only; the row cannot and must not be deleted. The fix is to accept the bounded optional `trace_context` field in the validator.

## Reason surfacing

`chat.py` drops the envelope reason; the panel note is a fixed text. Needed: carry an allowlisted hold reason to the note.

## Excluded

liability-unknown, financial-meter-unavailable and duplicate-attempt are not the cause: the failing read precedes them. Partition headroom is 6326 rows; 253 liability-unknown and 1035 authority-unknown alerts are workflow-only history (follow-up: alert flood volume).
