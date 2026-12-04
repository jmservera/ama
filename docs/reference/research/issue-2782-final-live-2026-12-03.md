---
title: Issue 2782 final live baseline cycle
description: Evidence for the 2026-12-03 live check, reset dry run, apply and re-check of the demo baseline on revision 0000331, with receiver diagnosis and per-criterion proof (issue 2782)
ms.date: 2026-12-03
---

Synthetic demo data only. Refs #2782. Read-only `az`, Log Analytics queries and the allowlisted reset script; no Azure resource was created or changed. Narrative and results: [baseline-cycle-2026-12-03](../../capstone/demo/baseline-cycle-2026-12-03.md).

## Evidence

Raw outputs (ids, counts and states only) are in [issue-2782-final-live-2026-12-03/](./issue-2782-final-live-2026-12-03/):

* `check-1-before.txt`, `reset-2-dry-run.txt`, `reset-3-apply.txt`, `apply/` (`before.json`, `after.json`, `report.md`), `check-4-after.txt`.
* Receiver diagnosis queries, run against workspace `log-cutover-test`: `ContainerAppConsoleLogs | where ContainerName has 'live-receiver'` and `ContainerAppSystemLogs | where Log has 'live-receiver-<execution>'`. Findings: `Cannot run: SENSOR_WRITE_LOCK_BUSY` (03:07, 07:00, 12:30, 14:01), `Cannot run: IOT_RECEIVE_FAILED` with an Event Hub `ConnectError` (14:32), exit code 2 in both cases.

## Per-criterion table

| Criterion | Status | Evidence and limit |
| --- | --- | --- |
| 0031 checklist EPC and Survey only | Proven | Check PASS and reset row `ok` at 14:15 and 14:40 |
| 0031 waiting on Aadi Kapoor | Proven | Same rows |
| 0031 zero AI suggestions | Proven | `0 unreviewed AI proposals`; ledger rows are history and not counted |
| 0029 sharing withheld | Proven | Check PASS: `consent-withheld`, 0 readings |
| Cohort 20 homes, 10 granted and 10 declined | Proven | Check PASS and reset dry run read the 20 spec homes, 10 granted, 10 withheld |
| Consent expiry on or after 2026-12-21 | Unproven here | No API exposes it; the SQL job of [the earlier live apply](./issue-2782-live-apply-2026-12-03.md) read 2026-12-21T12:50Z, not repeated |
| `assistant_events` prune | Unproven | Append-only ledger table; deleting would defeat the ledger |
| job-live-receiver latest Succeeded | Unproven | Diagnosed as transient lock-busy and connect faults; slots 14:00 and 14:30 failed |
| Build commit shown | Unproven | Recipe documented; the deployed API image still lacks the commit |
| Before and after recorded | Proven | Report and evidence files above |
| Hosted CI | Unproven | Not pushed |
