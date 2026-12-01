---
title: Issue 2600 round 2 critique (2026-12-01)
ms.date: 2026-12-01
---

Executed once. Verdict: Proceed with conditions, applied directly.

* C1: the code must be content-free and drawn from a fixed vocabulary; no model text, ids or values. Applied.
* C2: no deployment (reserved to the coordinator); live effect stays unproven and is stated so. Applied.
* C3: src change takes the full tier but `rpi-checks.py --all` is not run; run targeted core and api tests, mypy and ruff, and say what did not run. Applied.
* C4: existing record consumers (SQL persistence, projections, schema tests) must tolerate the new key; run their tests. Applied.
