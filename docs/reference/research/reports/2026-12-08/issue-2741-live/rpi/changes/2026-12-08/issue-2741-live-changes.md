# Changes: issue 2741 live briefing citations

Tier: FULL (src changed); `rpi-checks.py --all` not run here, the coordinator runs gates.

## Files

* `src/core/src/zava_forward/core/ai_tasks.py`: `expand_marker`; `analyse` expands joined-label markers.
* `src/core/src/zava_forward/core/ai_prompts.py`: one label per bracket in `CITATION_RULE`.
* `src/core/tests/test_ai_statement_sources.py`: 3 regression tests (2 fail without the fix).
* `docs/reference/research/2026-12-08-issue-2741-briefing-citations-live.md` (+ evidence folder), `docs/reference/log.md`, `docs/reference/README.md`.

## Validation

* Core `test_ai_*` 194 OK; API `test_ai_tasks` 116 OK; ruff check/format clean; API mypy clean; core mypy shows the same 3 pre-existing errors in untouched files.
* Full core discover hit the 1700 s cap (no result); not claimed.

## Per-criterion table

| Criterion | Proven? | Basis |
| --- | --- | --- |
| No greeting as an item | Proven (live) | live JSON, 3 statements, none a salutation |
| Each item cites sources with openable references | Partly | openable `case_refs` proven live; checked citations proven by unit tests only; no redeploy, live `Sources used` unproven |
| Content matches case data | Proven (sampled live response) | values match the record facts |
| Regression tests | Proven | new and existing AI tests pass |
| Telemetry keeps working | Proven | live `meter_id`/`meter_root`, `test_ai_consumption*` pass, meter code unchanged |
