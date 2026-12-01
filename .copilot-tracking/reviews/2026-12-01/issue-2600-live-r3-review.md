---
title: Issue 2600 round 3 review (2026-12-01)
ms.date: 2026-12-01
---

Executed once after implementation. Outcome: Conformant with stated limits.

* Boundary: `ai_tasks.priority_cite_instruction`, one call-site change in `Store.ai_priority`, one test, the round 3 note, index and log.
* Checked: `PROMPTS`, `CITATION_RULE`, `resolve`, critical-miss and withheld-value checks are untouched; the labels are the role-filtered `source_labels` already used by other tasks; `prompt_version` is unchanged, so the provisioned release records stay valid; no Azure change; no secret in artifacts or scripts (credentials are read at runtime only).
* Finding R1 (routed, not fixed here): the priority prompt grows by up to 14 labels per case; token cost is unmeasured. Route: a later deployment round measures it.
* Finding R2 (routed): live effect and the root-cause hypothesis stay unproven until the commit is deployed and `validation_failure` is re-read; the number of items returned and dropped is still not recorded for rejected runs.
* Finding R3 (routed): the 19:47 to 20:03 API stall is unexplained.
* Validation basis: 882 core and 293 api targeted tests, ruff and mypy as recorded in the changes record; no full gate, hosted CI or live check.
