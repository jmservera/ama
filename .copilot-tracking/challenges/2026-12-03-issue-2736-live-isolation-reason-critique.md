---
title: Issue 2736 isolation reason critique
ms.date: 2026-12-03
---

Critique executed once, inline. Verdict: proceed with direct amendments.

* Risk: a one-word reason could itself be sensitive (for example a surname). Amendment: limit to at most 6 letters and alphabetic only, and keep the skip to upload reason leaves; names at name fields are untouched. Residual: a very short one-word reason naming something sensitive is no longer withheld; accepted because the free-text field is a change justification and the gate keeps every multi-word reason.
* Risk: the own-case check would still withhold `review` on the selected case. Amendment: apply the same predicate in `withheld_case_values`.
* Risk: weakening isolation. Amendment: regression test must prove a multi-word other-case reason and a 7-letter one-word reason still yield `isolation-withheld`.
* Do not delete live data or change the gate thresholds.
