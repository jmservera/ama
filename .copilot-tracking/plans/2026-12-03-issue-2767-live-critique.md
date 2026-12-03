---
title: Issue 2767 plan critique (single pass)
ms.date: 2026-12-03
---

Execution: once, on the final candidate. Verdict: proceed with changes; all applied, none conflicts with a confirmed decision.

1. Direct seed writes bypass `add_document`; applied: reuse the same scan call and record shape, add marker and audit entry.
2. Seeding must not trigger 200 AI calls; applied: scheduling lives in the server upload branch, not in the store.
3. Restart leaves documents queued forever; applied: `interrupted` state from active-job tracking.
4. Exception text could leak to the UI; applied: fixed messages only.
5. Replica or restart loses an in-memory result; applied: result persisted on the document, polled from the store.
6. Existing tests may race the new thread; applied: run the full API test discovery and make the service injectable and disableable.
7. Live deploy is out of scope for the authority given; recorded as unproven, not claimed.
