---
title: Issue 2773 r2 critique
ms.date: 2026-12-03
---

Critique executed once. Verdict: proceed with changes.

* Finding 1 (applied): exempt only the closed vocabulary values `template`, `decision`, `model` at `analysis.gap.source` and `analysis.summary_source`; do not exempt by length or leaf name alone.
* Finding 2 (applied): the fix covers both `out_of_scope_values` and `withheld_case_values`, as #2774 did.
* Finding 3 (applied): do not claim the live withholds are fixed; the contacts purpose and invoice status triggers stay unproven and the fix cannot be verified live without a deploy.
* Chat relaxations, telemetry and other isolation rules are untouched.
