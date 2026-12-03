---
title: Issue 2768 plan critique
ms.date: 2026-12-03
---

Critique executed once, on the final candidate plan.

Verdict: proceed with changes.

| Finding | Disposition |
| --- | --- |
| A cursor holding only the id loses rank, and a state change between pages could skip a row | Applied: the next-page rank is read from the cursor row; the limitation is recorded as accepted for a read-only listing |
| A new composite cursor format would break the web client, CSV export and reset script | Applied: cursor stays 64 hex id |
| Deleting failed rows to clean the demo | Rejected: ledger is append-only (owner design, F6) |
| Generating new live proposals on 0029 or 0031 | Rejected: baseline requires zero AI suggestions there |
| Unknown cursor must still be refused | Applied: raise the existing invalid cursor error |
