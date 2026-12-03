---
title: Issue 2773 r2 plan
ms.date: 2026-12-03
---

1. Add `_is_provenance_label` in `projection.py` and skip it in both value collectors.
2. Add one focused test in `test_reference_grounding.py` (label not withheld, a real value in the same field still withheld).
3. Run core targeted tests and mypy; classify tier FULL (src change), record that the full gate is the coordinator's.
4. Record live evals, per-criterion table in a research note, index and log entries.
