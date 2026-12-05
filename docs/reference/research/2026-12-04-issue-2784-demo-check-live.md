---
title: Issue 2784 demo baseline check, live proof and gap-check defect
description: Per-criterion proof of scripts/demo/check_demo_baseline.py and make demo-check against the demo deployment, 4 December 2026
ms.date: 2026-12-04
---

Refs #2784 (spec #2781, reset #2783). Synthetic demo only. Run 2026-12-04 about 23:21 to 23:35 UTC against `ca-cutover-test-demo-api` revision `0000347` in resource group `ama`, signed in with the owner's test user (read at runtime, never printed). Output was scanned for credentials; the only `@` characters are source ids such as `awaabs-law-regulations-2025@v2`.

The earlier [issue 2784 note](./issue-2784-live-2026-12-04.md) recorded 0 FAIL; the failures below are drift since then (extra files on ZF-2025-0031, stale 0355 reading, alert rows).

## Runs

| Run | Command | Result |
| --- | --- | --- |
| 1 | `python3 scripts/demo/check_demo_baseline.py --json` | Exit 1; 48 PASS, 7 FAIL, 5 BLOCKED, 2 NOT RUN |
| 2 | `make demo-check ARGS="--with-model-call --skip-deployment"` | make exit 2 (the script's exit 1); 40 PASS, 5 FAIL, 4 BLOCKED, 1 NOT RUN; 6 Awaab's Law answers all PASS (4 to 9 s, each citing the Phase 1 guidance and the regulations) |
| 3 | probe of `POST /api/cases/{id}/gap-check` | ZF-2025-0029 200; ZF-2025-0031 404 `Case not found.` |

## Findings that are real demo drift, not checker defects

The checker is read-only and reports these truthfully; repairing them is `make demo-reset` or owner work, outside this issue.

* ZF-2025-0031 has Design on its checklist and two readable files outside the seed (`live-async-2.txt` twice), and the Assessment step shows Done. The seed is EPC and Survey only.
* ZF-2025-0355 reading is stale (900 second limit).
* Background alert rows in the last 3 hours: 473 against a limit of 200.
* The API image reports `commit=unknown` (built without `ZF_BUILD_COMMIT`; see `scripts/demo/README.md`).

## Defect found and fixed

Run 2 reported `gap check answered` BLOCKED with `HTTP 404 for gap-check` on ZF-2025-0031 while the case itself read fine. The route maps any `KeyError` to `Case not found.`. `gap_check.run` read every readable document's bytes with `docstore.get`, which raises `KeyError` for a record whose bytes are not stored. One such record therefore turned the check into a false "case not found" for the whole case. A unit test reproduced the `KeyError`; `run` now skips a record with no stored bytes. The live cause (which of the two extra files has no bytes) was not read from the blob store, so the link between the live 404 and this exact path is inferred from the code, not observed. Test: `test_document_without_stored_bytes_is_skipped_not_a_missing_case` in `src/api/tests/test_gap_check.py`. The change is in `src/`, so the full tier applies; the coordinator runs the gate, and it is not deployed.

## Per-criterion table

| Criterion (issue text) | Status | Evidence |
| --- | --- | --- |
| Read-only | Proven for GET paths; one declared exception | `StaffReader.request` raises on any non-GET; the only POST is the model-call chat and gap check, behind `--with-model-call`. Run 1 made no write. Run 3 (a probe, not the script) posted gap-check on ZF-2025-0029, which the API documents as read-only |
| PASS, FAIL, BLOCKED, NOT RUN per area | Proven | tables in runs 1 and 2 cover 11 areas, all four statuses appear |
| Areas: deployment, Aadi, 0031, 0029, sensors, AI, wow figure, time-dependent values | Proven | each present in the summary table with live detail (for example Aadi mine 133, wow N 4 X 3 including ZF-2025-0031) |
| Exit 0 only if all required pass | Proven | exit 1 with 7 required FAIL; 46 unit tests pass; `make demo-check` passes the code through |
| `make demo-check` | Proven | run 2 |
| Law store check | Proven | 16 sources, 1313 provisions |
| Release expiry warning before 2026-12-14 11:30 CET | Partly proven | the check reports BLOCKED because no GET exposes the stored expiry; the SQL read in [baseline-cycle-2026-12-04](../../capstone/demo/baseline-cycle-2026-12-04.md) shows 8 active releases to 2028-12-31, not re-read here (private SQL) |
| Optional `--with-model-call` | Proven | run 2, 6 of 6 answers PASS with conversation ids |
| Displayed time-dependent values (option b) | Proven | handoff due 2026-10-16 precedes the demo date; days in stage 212 |
| Consent expiry after 14 December | Unproven | stored in private SQL; the SQL read of the same note shows 2029-01-01, not repeated |
| AI summary permission unchecked (0029) | Unproven | resident app only; no resident sign-in used for this check |
| Required checks all pass on the live demo today | Not met | 7 required FAIL listed above (real drift) |
| Depends on 2781 | Met | `docs/capstone/demo/demo-baseline.md` exists |

Not needed for the demo by owner decision of 2026-11-18: billing reconciliation, DPO and Legal approval, person-run assistive-technology testing. No Azure resource was created or changed.
