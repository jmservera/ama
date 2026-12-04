---
title: Changes for issue 2741 live round 7
ms.date: 2026-12-04
---

Planned changes (record before source edit): port the two briefing fixes from a1d251e417 to `src/core/src/zava_forward/core/ai_tasks.py` and `src/api/tests/test_ai_tasks.py`; add research note, evidence and index/log entries. Tier: FULL for the src change (coordinator owns the gate; `rpi-checks.py --all` not run).

## Changes made

* `src/core/src/zava_forward/core/ai_tasks.py`: `NEGATED_SAFETY`, `split_case_markers`, used in `briefing_items` and `finish`.
* `src/api/tests/test_ai_tasks.py`: two regression tests.
* `docs/reference/research/issue-2741-live-r7-2026-12-04.md` and `2026-12-04-issue-2741-live-r7/` evidence; index and log updated.

Validation: 111 targeted tests OK; api mypy clean; core mypy 3 pre-existing errors; ruff check clean. No divergence from plan.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live (rules path); unit test for AI path | 4 live calls, none a greeting |
| Items cite sources with openable references | Proven live (rules path; AI record-match in round 3); model-emitted citations unproven | Open case and Sources used links to `#/case/<id>` |
| Content matches case data | Partly proven | Stage and days match records; no accuracy rate; AI wording not sampled (DispatchHeld) |
| Regression tests | Proven | 111 OK; full api discovery not run |
| Telemetry keeps working | Not re-proven today | Dispatch held, no model span; round 3: 17 spans, 0 failed |

Unproven: the fixes live (not deployed), AI wording, model citations, accuracy rate, full-tier receipt (coordinator gate).
