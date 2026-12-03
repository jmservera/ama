---
title: Issue 2736 verify5 critique
ms.date: 2026-12-03
---

Critique executed once. Verdict: proceed.

* Risk: exempting `raised_by` could hide a real identity. Mitigation: exempt only exact normalized matches of the closed role labels at a `raised_by` leaf; free text and names stay withheld.
* Risk: the PAS 2035 routing change could let a sign-off question bypass the rules. Mitigation: skip rules-first only when the question names a reference document (standard, overview, annex, licensed) and no sign-off, coordinator, design-version, claim or safety wording.
* Both changes get focused tests; `chat_evaluation` and the isolation tests run unchanged.
