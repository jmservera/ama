---
title: Issue 470 live details (2026-12-01)
ms.date: 2026-12-01
---

Phase 1: after the span table, add `| Group | Before median (s) | After median (s) | Delta (s) |` rows from `report[arm]["group_wall_median"]`, sorted by group, for groups present in both arms.

Phase 2: assert the header and one group row in the existing test.
