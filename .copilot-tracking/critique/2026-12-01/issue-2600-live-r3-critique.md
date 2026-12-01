---
title: Issue 2600 round 3 critique (2026-12-01)
ms.date: 2026-12-01
---

Executed once on the final candidate. Verdict: Proceed with conditions, applied directly.

* C1: do not edit `PROMPTS['priority']` or `CITATION_RULE`; that changes `prompt_version` and orphans the provisioned release record. Applied (block appended at the call site, as other tasks do).
* C2: do not loosen `resolve`, the critical-miss rule or withheld-value checks. Applied.
* C3: the block must use the same `source_labels` (already role-filtered through `reason_ok`) so no extra personal data reaches the model. Applied.
* C4: prompt size grows (up to 14 labels for each of 40 cases); cap labels as `cite_instruction` does and state the token cost as an open point.
* C5: live effect is unproven until deployed; deployment is the coordinator's. State that.
* C6: tier FULL; run targeted core and api tests, mypy and ruff; never `--all`.
