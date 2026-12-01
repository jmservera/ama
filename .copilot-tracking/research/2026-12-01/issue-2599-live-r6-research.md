# Issue 2599 r6 research: per-case SQL round trips in listing.views

Disposition: executed. Planning Readiness: Ready. Refs #2599. `sensor_consumer.py` untouched.

Owner measurement: revision 0000276 shows `listing.views` 25 to 31 s at under 0.15 vCPU over 46 distinct cases (about 0.55 s per case), so the stage waits on SQL round trips. r5 (profile note `docs/reference/research/issue-2599-views-stage-cpu-profile-2026-12-01.md`) removed CPU hot paths. The 0000276 note named in the brief is not in this worktree; the owner figures are taken from the brief.

## Method

Temporary probe (deleted) on the `ListingReadCount` seed: 5 sensor homes plus 41 cloned cases with one stock-prioritisation task each, `_listing` run under `sqlite3.set_trace_callback`, statements normalised and counted. Result: 50 tasks, 38 distinct cases, 147 statements.

## Per-case reads in the views stage

| Kind | Statements | Source | Scales with |
| --- | --- | --- | --- |
| Case row `SELECT body FROM cases WHERE id=?` | 38 | `authorize` via `raw_row` key `case-row` | cases |
| `now()` | 15 | `snapshot` (quality-evidence `capture_source`), per-capability `admission` and `release_reference` | cases (quality) plus capabilities |
| Sensor readings: window, future, before, after | about 4 per quality home | `sensor_view.capture_source` | quality homes |
| Sensor consent: home controls, index marker, two COUNTs, trigger guard, control bodies | 6 to 8 per home (global ones repeat), run again in `_sensors_granted` | `sensor_view._controls` | quality homes |
| `meta` value (procurement) | per works-resident case | `snapshot` | cases (works) |
| `release`, `continuity`, `admission`, `open_suspension`, gate hold | 1 per capability | `once` memo, flat | capabilities (not per case) |

The quality-evidence path costs about 14 round trips per home; at tens of ms per Azure SQL round trip that matches 0.55 s per case.

## Fix candidates

1. Prefetch case rows once (`id IN (...)`, chunked) and seed the listing memo `case-row` keys.
2. One `now()` per listing, passed to `snapshot`.
3. Procurement meta once per listing.
4. Set-based sensor reads for all quality homes: `ROW_NUMBER() OVER (PARTITION BY home_id)` for window, future, before, after; one control-home read and one chunked control-body read for all homes; global consent markers once.

## Limits

No deploy or live re-measure (out of scope for the demo cap on changes; needs a gated deploy). Local counts are the evidence.
