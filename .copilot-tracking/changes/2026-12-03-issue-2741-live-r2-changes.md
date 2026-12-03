---
title: Issue 2741 live round 2 changes
description: Changes record, opened before source edits
ms.date: 2026-12-03
---

## Planned changes

* `src/core/src/zava_forward/core/ai_tasks.py`: `briefing_items` resolves comma or semicolon separated case-id markers.
* `src/api/tests/test_ai_tasks.py`: test.
* `docs/reference/research/issue-2741-live-r2-2026-12-03.md`, index, log.

## Completed

* All planned items done, no divergences. Validation and limits: see [research note](../../docs/reference/research/issue-2741-live-r2-2026-12-03.md). Tier full (src change), local commit only; no full-tier receipt; no redeploy.
* Web guidance: no web file changed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live | 3 statements, none a greeting, `dropped_uncited` 1 |
| Each item cites sources with openable references | Partly proven live | 1 of 3 live items record-matched; 2 blocked by multi-id marker defect; fix proven by unit test, live needs redeploy (not authorised) |
| Content matches case data | Partly proven | sampled figures match live case data; model wording varies |
| Regression tests | Proven | new test; 164 api and 70 core tests OK (targeted) |
| Telemetry keeps working | Proven earlier | round 1 App Insights; no telemetry code changed |
