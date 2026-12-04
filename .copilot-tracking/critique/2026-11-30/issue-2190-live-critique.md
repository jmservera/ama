---
title: Issue 2190 critique, 2026-11-30
ms.date: 2026-11-30
---

Executed once. Verdict: Approve with conditions.

* Moving the pointer is a harness change, not a relaxation: every assertion stays, and the hover assertion still runs after `sign.hover()`. Condition: verify the hypothesis (the failure disappears with the move, the note stays hidden by default for a real user) and do not alter chat CSS.
* Alternative rejected: changing CSS to ignore hover on open would change product behaviour.
* Condition: 6 consecutive passing runs after the change; report any `late_success` or option-count failures honestly.
* No deterministic regression test exists for a pointer-position artefact; the browser check itself is the test. Record this as unproven in the table.
