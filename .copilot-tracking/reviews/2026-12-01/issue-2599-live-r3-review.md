---
title: Issue 2599 r3 review (one pass)
ms.date: 2026-12-01
---

Execution: once, after implementation, by diff read plus the recorded test runs. Outcome: conformant with stated limits. Boundary: the working-tree diff against `f875356a09`.

| Check | Result |
| --- | --- |
| Consent semantics preserved (declined or unknown still withholds; completeness and-chain unchanged) | Pass; new decline test through the listing, existing sensor suites green |
| Memo scope limited to one listing; dispatch and send paths unchanged | Pass |
| No `sensor_consumer.py` change; page size, cursor and response shape unchanged | Pass |
| SQL Server parameter limit | Pass; chunks of 500 under 2100 |
| Test of the fix fails without it | Pass (300 against 10) |

Findings routed to later work (not reopened here):

1. Medium: the batched map is matched in Python by exact `sensor_id`; under a case-insensitive SQL Server collation a differently cased id would now fail closed (withhold) where the per-row equality would have matched. Ids come from the stored index and readings in their stored case, so this is not expected; confirm on SQL Server.
2. Live under-10 s is unproven until a deploy; remaining cost is the 866 KB body and per-case snapshot and staff reads (paging needs a UI contract change).
3. `rai-metrics` stays blocked until the 24 h window clears.
