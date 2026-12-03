---
title: Issue 2736 withhold-diag critique
ms.date: 2026-12-03
---

Critique executed once on the final candidate. Verdict: proceed with direct amendments.

* Risk: a diagnostic could leak reply or resident text. Amendment: only integers, fixed enum names and booleans are stored; token values are never copied and the guard's free-text `reasons` are excluded. A test asserts the planted token string and reply text are absent from the receipt and the log record.
* Risk: a new receipt key could break strict receipt or consumption consumers. Amendment: add the key only on withheld replies, and run the consumption and telemetry tests.
* Risk: the added citation key could break exact-equality tests or the chat widget. Amendment: add `reference` only for `regulatory-reference` citations with a known provision; the widget reads `source_kind`, `id`, `text` only.
* Risk: the hash differs between the bundle (`content_hash`) and the snapshot citations in `attach_snapshot`. Amendment: expose the bundle's `content_hash` under that same name and say so in the code.
* Rejected: relaxing the `complete`/status gate or isolation matching, which the owner forbade.
* Out of scope: live proof of the new fields needs a deploy, which the worker does not do.
