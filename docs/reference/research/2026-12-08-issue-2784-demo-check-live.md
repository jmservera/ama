---
title: Issue 2784 demo baseline check, live re-run and map timeout classification
description: Per-criterion proof of scripts/demo/check_demo_baseline.py and make demo-check on the demo deployment, 8 December 2026
ms.date: 2026-12-08
---

Refs #2784 (spec #2781, reset #2783). Synthetic demo only. Runs 2026-12-08 01:19 to 01:50 UTC against `ca-cutover-test-demo-api` revision `ca-cutover-test-demo-api--e646b8c2dd0` (image tag 646b8c2dd0), resource group `ama`, signed in with the owner's test user read at runtime and never printed. Outputs were scanned; no credential appears. Follows the [4 December note](./2026-12-04-issue-2784-demo-check-live.md).

## Runs

| Run | Command | Result | Output |
| --- | --- | --- | --- |
| 1 | `python3 scripts/demo/check_demo_baseline.py` | exit 1; 51 PASS, 1 FAIL, 6 BLOCKED, 2 NOT RUN | [run 1](./2026-12-08-issue-2784-run1-output.txt) |
| 2 | `python3 scripts/demo/check_demo_baseline.py --skip-deployment` | exit 1; 24 PASS, 1 FAIL, 4 BLOCKED, 3 NOT RUN | [run 2](./2026-12-08-issue-2784-run2-output.txt) |

Drift reported on 4 December is gone: deployment all PASS (healthy single revisions, `build commit 646b8c2dd0`), ZF-2025-0031 seed correct (EPC and Survey only, 0 readable files outside the seed), alert rows 44 against a limit of 200, law store 16 sources and 1313 provisions.

## Finding: load, and a classification defect

The container log shows `http-slow GET /api/me status=200 seconds=30 to 96` during the runs. Run 1 therefore got `HTTP 500 for /api/me` (Aadi BLOCKED) and the map step timed out; run 2 timed out reading the ZF-2025-0031 case (120 s). The checker defines FAIL as a value read that differs, BLOCKED as a value that cannot be read. The map step reported `FAIL after 0 clicks: TimeoutError`, which is an unread value. Fixed in `scripts/demo/check_demo_baseline.py`: a `TimeoutError` before the first click is BLOCKED. Test: `MapRouteUnreadableTests`. Exit semantics are unchanged (a required BLOCKED still exits 1). The cause of the slowness (concurrent coordinator runs on the shared demo, or a stuck worker) was not isolated and is not claimed. Run 1 also reports the map FAIL `no grouped marker` under the same load; it is not shown to be a real defect and is unproven either way.

## Per-criterion table

| Criterion (issue text) | Status | Evidence |
| --- | --- | --- |
| Script exists, `make demo-check` runs it | Proven | both runs; target in `Makefile` |
| Read-only | Proven | `StaffReader.request` refuses non-GET; runs made no write (no `--with-model-call`) |
| PASS, FAIL, BLOCKED, NOT RUN per area | Proven | both tables show all four statuses |
| Areas: deployment, Aadi, 0031, 0029, sensors, AI, wow figure, time-dependent values | Proven | run 1 and run 2 summary tables (wow figure PASS in run 2, NOT RUN in run 1 because `/api/me` and handoffs were unreadable under load) |
| Exit 0 only if all required pass | Proven | exit 1 with required rows not PASS; 64 unit tests pass |
| AI law store | Proven | 16 sources, 1313 provisions |
| Release expiry warns before 2026-12-14 11:30 CET | Unproven here | check reports BLOCKED (`no dated release version`); no GET exposes the expiry; the [4 December SQL read](../../capstone/demo/baseline-cycle-2026-12-04.md) shows 8 releases to 2028-12-31, not repeated (private SQL) |
| Optional `--with-model-call` | Proven earlier, not re-run | 4 December run 2 (6 of 6 answers PASS); not repeated because it writes demo records and the API was slow |
| Displayed time-dependent values (option b) | Proven in run 1 | time-dependent values PASS |
| Consent expiry after 14 December | Unproven | private SQL, no staff API |
| AI summary permission unchecked (0029) | Unproven | resident app only, no resident sign-in used |
| All required checks pass live today (exit 0) | Not met | required BLOCKED: Aadi identity, consent expiry, release expiry (and map under load) |
| Depends on 2781 | Met | `docs/capstone/demo/demo-baseline.md` exists |

Not needed for the demo by owner decision of 2026-11-18: billing reconciliation, DPO and Legal approval, person-run assistive-technology testing. No Azure resource was created or changed. Evidence for the `/api/me` slowness is the container log only; the 500 status was not traced to a cause.
