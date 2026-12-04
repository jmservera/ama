---
title: Issue 2599 r3 critique (one pass)
ms.date: 2026-12-01
---

Execution: once, by the planner on the final candidate. Verdict: approve with conditions.

| Finding | Disposition |
| --- | --- |
| Batching `IN (...)` could exceed driver parameter limits on SQL Server (2100) | Applied: chunk at 500 |
| Memoising consent could serve stale consent inside one listing | Rejected as a risk: the listing runs on one connection for one request and already memoises authorise, snapshot and release reads; the memo dies with the call |
| `_controls` `complete` logic could change with batching | Applied: keep the per-sensor loop and its and-chain over the fetched map; add a decline test through the listing |
| Paging the response (fewer than 50) would cut the 866 KB body | Deferred as follow-up: needs a UI contract change (`assistants.js` cursor use); out of scope |
| Live seconds cannot be shown locally | Applied: state statement counts as the evidence and mark the live criterion unproven |
