---
title: Issue 2736 verify3 critique
ms.date: 2026-12-03
---

Critique executed once. Verdict: proceed.

* Risk: a rules fallback after `isolation-withheld` could weaken isolation. Disposition: the rules answer reads only `case_facts` of the current role; test that a hidden value never reaches the reply. Applied.
* Risk: the exact hidden value is unprovable without private data. Disposition: add a log-only gate and match-length diagnostic, never the value. Applied.
* Rejected: relaxing the withheld-value length thresholds (weakens isolation).
