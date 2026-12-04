---
title: Issue 2739 research 2026-12-04
description: Research opening, prior evidence and open criteria
ms.date: 2026-12-04
---

Disposition: executed (re-check). Prior notes: issue-2739-general-trace-2026-12-02 and issue-2739-live-2026-12-03. Open: C5 deployed proof (image now 185285d3a contains the 429 fix), C6 Foundry rendering, C7 old errors. Issue has no checklist and no comments.

## Findings

* Active API revision 0000345 runs image 185285d3a (created 2026-12-04 21:10 UTC), which contains the 429 zero-settlement fix.
* Since 14:45 UTC, 429 bursts (14:45, 16:39, 17:36, 18:25, 20:58, 21:18) are not followed by `liability-unknown`; the 429 defect stays fixed (C5 proven on the deployed fix, by sequence).
* Remaining `liability-unknown` holds (312 in 2 days) follow `ProgrammingError:sql_error` chat spans (41, 15 to 40 s, raised at mssqlstore `_run`, the 15 s write-lock timeout) or an `http_500`/timeout (fail-closed by design). In `complete_in`/`_read`, a reservation without a completion is held `liability-unknown` after 40 s, so a settlement write that hits the lock timeout leaves the reservation unsettled and holds the window. This is a real, still-open defect on the deployed image.
* 1804 `DispatchHeld:meter-capacity-reached` (16:49 on 12-03 to 10:49 on 12-04) is the ledger row cap, a separate issue (2829), not changed here.
* A sibling local branch (test/code-live-20261204T163104Z) carries a candidate fix on an older base; only its relevant parts are ported.
* Planning Readiness: Ready.
