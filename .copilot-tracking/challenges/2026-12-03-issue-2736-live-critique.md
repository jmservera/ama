---
title: Issue 2736 live critique
ms.date: 2026-12-03
---

Single final-candidate critique (executed once). Verdict: proceed with two narrowings.

* Risk: echoing numbers from the question could let a hallucinated figure through. Disposition (applied directly): only identifiers shaped like a named standard (2 or more letters then 3 to 5 digits) are accepted, and only their digits; currency, plain numbers and status words are still checked against sources.
* Risk: relaxing `complete` could hide a real claim. Disposition (applied directly): relax only when followed by `details` (implementation narrowed further after an existing test showed a wider noun list weakened the status check); "is complete", "completed" and "complete record" stay claims.
* Risk: changing the freshness query could weaken the scope-change guard. Disposition: the guard still compares the live bundle for the same query used for the draft, so a source change mid-call is still withheld (existing test `test_mid_call_source_change_withholds_employee_reply` must pass).
* No conflict with confirmed owner decisions. No user decision required.
