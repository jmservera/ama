# Research: issue 2741 live briefing citations (2026-12-08)

Research disposition: executed. Planning Readiness: Ready.

## Symptom (live, revision with main 646b8c2dd0, API ca-cutover-test-demo-api)

Raw redacted response saved at `docs/reference/research/issue-2741-briefing-citations-live-2026-12-08/live-briefing-before.json`
(fetched 2026-12-08 with the existing demo session, no credentials printed): `source=ai`, `citations=[]`, `verified=false`,
8 `unresolved` entries, 3 statements each with `citation_basis=none`, so the panel shows `Sources used (0)`.

## Root cause

* `ai_prompts.CITATION_RULE` asks for one `[[CASE-ID: Label]]` per claim; the briefing facts block lists
  `ZF-... | address | name: stage, N days in stage, N open safety issues`.
* The model merges several labels into one marker, for example
  `[[ZF-2025-0122: Days in stage: 372; Open safety issues: 1]]` (all 8 unresolved entries have this shape).
* `ai_tasks.analyse` resolves a whole marker against `source_labels` with `resolve`, which needs an exact label match.
  Each part ("Days in stage: 372", "Open safety issues: 1") is a real label (`source_labels`), but the joined string is not,
  so every marker is "unresolved", `citations` is empty and `verified` is false.
* `briefing_items` only splits unresolved markers that are lists of bare case ids (`split_case_markers`), so the
  combined markers stay unresolved and never become item citations.
* The `store.briefing` template path and the meter (`finish` -> `publish_output`, `eligible=checked`) are unaffected,
  but a verified result also makes the AI answer meter-eligible; no event shape change is needed.

## Fix direction

1. Resolve a marker made of several `;`-joined labels of one case by splitting it into its labels (all parts must resolve).
2. Tell the model one label per bracket (prompt change; prompt_version hash changes by design).
3. Regression tests with the live marker shapes; keep the `ai_consumption` event shape untouched.

## Acceptance criteria status (issue 2741, before change)

| Criterion | Evidence |
| --- | --- |
| No greeting as an item | Live JSON: 3 statements, none a salutation (proven live) |
| Each item cites sources with openable references | `case_refs` present (openable links); citations empty (unproven before fix) |
| Content matches case data | Live statements match facts (days, addresses, safety); one multi-case "215 days" flagged by checker |
| Regression tests | To add |
| Telemetry keeps working | Live `meter_id`/`meter_root` present |
