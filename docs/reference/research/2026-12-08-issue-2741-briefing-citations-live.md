---
title: Issue 2741 live briefing citations
description: Why the live My Cases briefing returned no checked citations, the grounding fix and a per-criterion proof table
ms.date: 2026-12-08
---

Scope: the synthetic demo, desktop only. Live app `ca-cutover-test-demo-api`, signed in with the existing demo session (no credentials printed). Refs #2741.

## Live observation (2026-12-08, main 646b8c2dd0)

[live-briefing-before.json](./issue-2741-briefing-citations-live-2026-12-08/live-briefing-before.json) is the redacted `/api/briefing` response: `source=ai`, `citations=[]`, `verified=false`, 8 `unresolved` entries, three statements with `citation_basis=none` and `case_refs` present. The panel therefore shows `Sources used (0)` per item.

## Cause

The model joined several labels of one case into one marker, for example `[[ZF-2025-0122: Days in stage: 372; Open safety issues: 1]]`. `ai_tasks.analyse` matched the whole marker against `source_labels`; each part is a real label but the joined string is not, so all 8 markers were unresolved, no citation was kept and `verified` was false. `briefing_items` only split markers made of bare case ids.

## Change

* `ai_tasks.expand_marker` splits a `;`-joined marker into one marker per label when every part is a real label of that case; otherwise the marker stays whole and unresolved.
* `ai_prompts.CITATION_RULE` tells the model to put one label in each pair of brackets.
* Regression tests in `src/core/tests/test_ai_statement_sources.py` (joined labels resolve, become item citations, and a part that is not a label keeps the marker unresolved). Two of the three fail without the change.
* The `ai_consumption` meter event shape, `finish`, and the web panel are unchanged.

## Per-criterion table

| Criterion (issue 2741) | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live | Live JSON: three statements, none a salutation |
| Each item cites its sources with openable references | Partly proven | Openable `case_refs` proven live; checked citations fixed and proven by unit tests only; not redeployed, so the live `Sources used` count is unproven |
| Content matches case data | Proven for the sampled response | Days, addresses and open-safety flags in the live text match the ids in `unresolved`, which carry the record values |
| Regression tests | Proven | 14 tests in the file pass; 194 core `test_ai_*` and 116 API `test_ai_tasks` tests pass |
| Telemetry keeps working | Proven live and by test | Live response carries `meter_id` and `meter_root`; `test_ai_consumption*` pass; no meter code changed |

## Not done

No redeploy of the demo app (no production change authorised for this task), so the post-fix live panel is not shown. Full `src/core` run hit the 1700 s cap; AI-related suites and mypy for `src/api` ran instead. `src/core` mypy reports 3 errors in files this change does not touch (`telemetry.py`, `synthetic/device_provision.py`).
