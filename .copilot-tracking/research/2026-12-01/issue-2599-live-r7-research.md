# Issue 2599 r7 research: realistic-size profile of the proposals listing

Disposition: executed. Planning Readiness: Ready. Refs #2599. `sensor_consumer.py` untouched.

## Question

Live revision 0000277 takes 26 to 28 s for GET proposals, `listing.views` is 99 percent, no dependency span sits inside it and the CPU is saturated, yet the 20-task seed profiles at 0.18 s. Which in-process function is hot at live size?

## Method

* Dataset: `support/synthetic-data/retrofit-flow/zava-forward-year-one/generator/build_mvp_dataset.py` (seed 20260901, as-of 2026-10-13, the tests' fictional register `register()` in `src/core/tests/test_generated_dataset.py`) gives 980 synthetic cases (443 open). The first 46 open cases are loaded into a `SqlStore`; 50 tasks are enqueued and executed with the repo test provider: 18 funding-evidence, 18 assessment-preparation, 11 quality-evidence (each on a sensor home with granted controls and readings), 3 works-resident-coordination; 4 cases carry two tasks. No private dataset is read.
* Script: `live_profile.py` (evidence dir; copied into `docs/reference/research/issue-2599-realistic-profile-2026-12-01/`). `cProfile` on `Assistants._listing` as the Programme Manager.

## Findings (before)

* 50 tasks over 46 cases, 412 KB JSON (live 875 KB: richer case bodies), 51 SQL statements, wall 1.76 s (the 20-task seed: 0.18 s); cProfile 6.70 s.
* `projection.withheld_scope_values`: 46 calls, 5.85 s cumulative (87 percent). Each call, made once per case from `_view`, re-collects and re-normalises the strings of every other case in `store.cases` to find sensitive out-of-scope values (870,586 `_collect_case_strings` frames, 264,684 `normalize_visibility_text`). The work is cases x cases and depends only on the user, not the scope.
* `withheld_case_values` (192 calls, 1.12 s) is the next cost, linear in cases; JSON and SQL are not significant.

## Fix candidates

1. Compute the out-of-scope values once per listing (`out_of_scope_values`, memoised with `once`) and screen them per scope against the scoped visible text; replace the `any(nv in vis ...)` loop by a substring test on the newline-joined visible values (identical result).
2. Dedupe case_values and scope_values projection of the same case (not provably identical inputs: `c` is the authorised row, scope reads `store.cases`); left as follow-up.

## Telemetry

Span-only sub-stages inside `listing.views`: `listing.views.authorize`, `.snapshot`, `.sensors`, `.visibility`, `.guard`; closed vocabulary in `telemetry.StageName`; no meter instrument, no event field.

## Limits

Local SQLite; live is 875 KB and about 27 s, so the local ratio does not reproduce the live absolute time; the live criterion cannot be proven without a gated deploy.
