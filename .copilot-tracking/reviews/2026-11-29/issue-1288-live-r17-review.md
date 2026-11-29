---
title: Issue 1288 live r17 review
ms.date: 2026-11-29
---

Review executed once after implementation. Boundary: the two source files, the r17 research note, index and log entries, the evidence directory.

Outcome: conformant with open items routed to later work. No material finding against the source change.

## Checks

* The new rule names carry no matched text, so withheld content is not leaked. The view key is transient and not persisted.
* `_output_violates_visibility` behaviour is unchanged for existing callers; 174 tests pass (71 skipped without SQL Server).
* Evidence files contain no e-mail addresses or credentials; scripts read credential files at run time only.
* The live env vars were reverted (revision 209) and no throwaway resource exists.
* The claims in the research note match the per-criterion table: 3 and 5 partial, 4 and 8 unproven, 6 proven live, 7 proven locally only.

## Routed follow-ups

1. Deploy the fix, then rerun the walkthrough once the receiver and SQL are healthy (criteria 3, 4, 5, 8).
2. Investigate the `job-live-receiver` `SENSOR_SQL_UNAVAILABLE` failures from 16:00Z.
3. Show `role_withheld_reason` in the UI.
4. Clear the pending requested task `8f3b068b` in the demo DB.
