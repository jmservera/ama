---
title: Issue 2741 changes - record-matched citations
description: Changes record (opened before source edits)
ms.date: 2026-12-03
---

## Planned changes

* `src/core/src/zava_forward/core/ai_tasks.py`: `briefing_items` promotes record matches to `citations` with `citation_basis`.
* `src/api/src/zava_forward/api/web/app.js`: label record-matched sources.
* `src/api/tests/test_ai_tasks.py`: tests.
* `docs/reference/research/issue-2741-briefing-citations-2026-12-03.md`: per-criterion note.

## Completed

* All four planned items done as listed; no amendments or divergences. Web guidance: `app.js` edit is two lines of text and a conditional; the accessibility baseline and content standard tests pass. The web-design-guidelines source was not re-fetched (disclosed).
* Validation: api 162 tests OK; core 70 tests OK (freeze green); ruff clean; mypy api clean, core 3 pre-existing errors outside `ai_tasks.py`.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live earlier; unchanged | sibling live note; unit test OK |
| Each item cites sources with openable references | Proven locally, unproven live | new tests; live needs redeploy (not authorised) |
| Content matches case data | Unproven | flagged statements stay uncited; model wording varies |
| Regression tests | Proven | `test_ai_tasks.py` |
| Telemetry keeps working | Proven live earlier; code untouched | sibling live note |

Full details: [research note](../../docs/reference/research/issue-2741-briefing-citations-2026-12-03.md).
