---
title: Issue 2736 briefing writes critique
ms.date: 2026-12-03
---

Critique executed once on the final candidate plan. Verdict: proceed with direct amendments.

* Risk: the `ai_run` audit text must stay identical. Amendment: build it from the published result (late and held results show `template`, model `None`).
* Risk: a financial-attribution hold rewrites the result after the record is saved. Amendment: the hold branch queues a second `ai_run` line with the final values inside its existing save, so the final outcome is still audited and no extra transaction appears.
* Risk: a busy lock must still return the unrecorded answer. Amendment: the audit now runs inside publish, so the same exception propagates through `briefing` and is handled unchanged.
* Rejected: dropping the `ai_run` audit (loses ledger entries); moving the write to a background thread (the record id would leave the response).
* Prompt text, sources and briefing content are untouched.
