---
title: Issue 2736 verify5 details
ms.date: 2026-12-03
---

Phase 2: `projection.py` add `_ROLE_LABELS` and `_is_role_label(path, nv)`; call in `withheld_case_values` and `out_of_scope_values`.
Phase 3: `chat_case_answers.py` add `reference_standard_question(text)`; `chat_panel.py` rules_first excludes it.
Tier FULL (src change) applies; the coordinator runs gates. No `rpi-checks.py --all`.
