---
title: Demo baseline cycle, 4 December 2026
description: Full check, reset dry run, apply and re-check of the synthetic demo baseline on API revision 0000332, with SQL expiry reads and the Send Email proof (issue 2786)
ms.date: 2026-12-04
---

Synthetic demo data only. Refs #2786. Resource group `ama`, profile `demo`, API revision `ca-cutover-test-demo-api--0000332` (100 percent, Healthy), resident app `ca-resident-demo--0000044`. Ids, counts and dates only. Raw outputs and method: [issue-2786-live-2026-12-04](../../reference/research/issue-2786-live-2026-12-04.md).

## Result

| Run | UTC | Outcome |
| --- | --- | --- |
| Check before | 04:56 | 33 PASS, 0 FAIL, 6 BLOCKED, 1 NOT RUN |
| Reset dry run | about 05:03 | Every finding ok, no actions |
| Reset apply | about 05:04 | Applied 0 actions, 1 manual item left (consent expiry read), exit 3 |
| Check after | about 05:05 | 33 PASS, 0 FAIL, 6 BLOCKED, 1 NOT RUN |

The check exits 1 only because two required rows are BLOCKED. Nothing drifted.

## The two required BLOCKED rows, read by SQL job

| Row | Read at 04:59 UTC | Meaning |
| --- | --- | --- |
| Consent expiry after 14 December | Policy window end 2029-01-01T15:55Z; all 21 cohort controls end 2029-01-01 | Later than the 2026-12-21 target; the demo is covered |
| Release expiry covers the demo | 8 active release records expire 2028-12-31T23:59:59Z; 7 revoked records are history | Covered; `DEMO-PROFILE-RELEASE-2701` was not re-issued |

The consent window differs from the 2026-12-21 read of 3 December, so another change moved it after that read. The `message` task has no release record, so the resident email draft is the labelled template draft.

## Other findings

* The `assistant_events` prune cannot be run: the table is an append-only ledger and the specification forbids deletes. The flag stays a no-op.
* Send Email beat on ZF-2025-0031, Playwright: 662-character draft with three headings, edit kept, one `window.open` to the Outlook compose deeplink with `subject` and `body`, popup at the Outlook sign-in, nothing sent.
* Rerun the check shortly before the panel (09:00 UTC on 14 December); receiver slots and sensor freshness move.

## Not touched

Roles, network, spend, model allowances, release limits, telemetry and ledger history. The throwaway job `job-tmp-2786` was deleted. No other Azure resource was created or changed.

## Evening rerun, 22:28 UTC

API revision `0000346` (image tag `r6-a4b3d4c02`) replaced `0000332`. The check found 53 PASS, 1 FAIL, 6 BLOCKED, 2 NOT RUN; the FAIL was the preflight tool rejecting the `r6-` tag prefix, fixed in `tools/demo_preflight.py`. After the fix: 54 PASS, 1 FAIL, 5 BLOCKED, 2 NOT RUN. The remaining FAIL is the build commit, which reads unknown because the image was built without `ZF_BUILD_COMMIT`; a rebuild and roll clears it. The reset dry run found no action. Details: [evening note](../../reference/research/issue-2786-live-2026-12-04-r2.md).
