---
title: Issue 2736 verify4 review
ms.date: 2026-12-03
---

Review executed once. Outcome: conformant with follow-ups.

* The diagnostic prints key paths and a length only; the new test asserts the value is absent after redaction.
* No isolation threshold, projection or gate decision changed; `chat_evaluation` passes.
* Follow-up 1: deploy and read `field=` for the safety question to name the colliding field.
* Follow-up 2: capability and safety questions still withhold on 0122 and 0148; fix once the field is known (for example, treat categorical enum fields separately) under owner review.
