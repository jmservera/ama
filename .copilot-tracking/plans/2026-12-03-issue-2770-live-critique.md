---
title: Issue 2770 live critique
ms.date: 2026-12-03
---

Critique executed once on the final candidate (documentation-only record, no source change). Verdict: proceed with changes; 3 applied.

* Applied: a direct insert into `reg_alert` was considered and rejected; it would fabricate engine output and misstate coverage.
* Applied: seeding a `reviewed` source row was considered and rejected; it is an irreversible legal-review claim the owner decision does not delegate to a worker.
* Applied: the 503s seen on the check route are attributed to write-lock contention already fixed for #2736, not claimed as a new defect.
* Rejected: adding a seed `check` to `SEED_CARDS`; it would invent a duration for a card whose clock says none is set, and does not change live cards (seed skips existing).
