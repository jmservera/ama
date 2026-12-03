---
title: Issue 2736 isolation reason details
ms.date: 2026-12-03
---

* `projection.py`: constant `_UPLOAD_REASON_ROOTS = {documents, document_history}`; predicate true when path[0] in roots, path[-1] == `reason`, normalized value alphabetic and at most 6 characters. Added to the skip chain beside `_is_role_label` in both collectors.
* Tests: unit tests on `out_of_scope_values` and `withheld_case_values`; chat test where a reference citation contains `review` and another case holds that reason (answer allowed) and where it holds a multi-word reason that the reply repeats (withheld).
