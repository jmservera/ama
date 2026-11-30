---
title: Issue 2190 review, 2026-11-30
ms.date: 2026-11-30
---

Executed once. Outcome: conformant with stated limits.

* CSS change: header `position:relative` is safe (no absolute children besides the note in the header); the note width follows the header. Only the chat widget uses these classes; `test_chat_panel` and web baseline tests pass.
* Check change: one pointer move; assertions intact; no relaxation.
* Open items (routed to later work): no deterministic regression test for `late_success`/option-count; hosted CI and complete gate unobserved; no narrow-dock browser assertion for the notice.
