---
title: Issue 2736 isolation-withheld reason collision research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

## Evidence

* Gate log (issue 2737 note): `reason=isolation-withheld gate=citation scope=other-case match_len=6 field=document_history.n.reason/documents.n.reason`.
* `chat_isolation.withheld_match` -> `projection.out_of_scope_values` collects every other case's values at high-sensitivity leaves (`reason` is one) with length >= 4; `first_withheld_value` matches values of 7 characters or fewer as whole words in the reply or citation text.
* Live scan as the test user (view=all, 443 cases, aggregated values only, scripts outside the repo): the only `documents`/`document_history` `reason` values of 4 to 12 characters are `new` (3, below the gate floor) and `review` (6). `review` sits on ZF-2025-0029, uploaded 2026-12-03 07:37 UTC (after revision 0000319) with source `zf-2025-survey`/`v2` by an earlier live test upload.
* Cause: the free-text upload reason `review` is an ordinary word that occurs in every reference citation, so the other-case gate withholds nearly every grounded answer.
* What changed since 0000319: no gate code change (git log of `chat_isolation.py`, `projection.py` shows only the diagnostic placeholder edits and the #2754 role-label skip). The data changed: an upload with reason `review` was added to the live store.

## Options

1. Skip one-word upload reasons of at most six letters at `documents.*.reason` and `document_history.*.reason` (chosen; narrow, mirrors the #2754 role-label skip).
2. Drop the `reason` leaf from the gate (rejected: free-text multi-word reasons can carry sensitive detail).
3. Delete the live record (rejected: production data change, and the gate would collide again on the next ordinary word).

Selected: option 1. Real leaks (a multi-word reason, a name, a longer word) stay withheld.
