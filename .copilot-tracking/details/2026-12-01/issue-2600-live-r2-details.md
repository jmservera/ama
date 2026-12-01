---
title: Issue 2600 round 2 details (2026-12-01)
ms.date: 2026-12-01
---

* `valid()` in `Store.ai_priority` sets a local `failure["code"]`; the code is published as `rec["validation_failure"]` only when the model was reached and the result is not model-origin. Codes: `not_json`, `not_list_of_objects`, `unknown_or_duplicate_case`, `missing_reason`, `no_cited_items`, `critical_miss`, `withheld_value`, `forbidden_term`, `empty_output`.
* Never include text. The test patches the model call to return fixed text.
