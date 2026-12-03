---
title: Issue 2736 live verify2 critique
ms.date: 2026-12-03
---

Single final-candidate critique (executed once). Verdict: proceed with narrowings.

* Risk: falling back to the rules answer after `isolation-withheld` could surface withheld values. Disposition (applied directly): `_rules_answer` builds only from `iso.case_facts` for the signed-in user and its output is cited; the fallback needs a case id and a model call, as today. The model text itself is never shown.
* Risk: relaxing `complete` for partial references could hide a real status claim. Disposition (applied directly): relax only when a partial reference is cited and `complete` is followed by a document noun (standard, document, text, specification) and preceded by `the`/`a`; "is complete" stays a claim.
* Risk: no live proof after the fix. Disposition: owner forbade production changes and pushes, so the fix is proven by local regression tests only and reported as unproven live.
* No conflict with confirmed owner decisions. No user decision required.
