---
title: Issue 2736 verify3 review
ms.date: 2026-12-03
---

Review executed once. Outcome: conformant with follow-ups.

* The diff only adds a diagnostic and a behaviour-preserving refactor; isolation gates and thresholds are unchanged; the log never carries the matched value (tested).
* Open: live general and safety withholds persist; exact colliding value unproven; deploy the diagnostic to read it.
