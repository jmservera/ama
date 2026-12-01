---
title: Issue 2600 round 2 plan (2026-12-01)
ms.date: 2026-12-01
---

Tier: FULL (src change), targeted local checks only; the coordinator runs the gate.

* [ ] Phase 1: add `PRIORITY_FAILURE_CODES` in `ai_tasks.py` and a `validation_failure` field on the priority record in `store.py`.
* [ ] Phase 2: unit test in `src/core/tests` for the classes (shape, critical_miss, forbidden_term, empty_output).
* [ ] Phase 3: run core tests touching priority, api tests, mypy, ruff; update the research note, index, log and the per-criterion table.
