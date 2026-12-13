---
title: Demo baseline reset
description: Dry-run-first reset of the synthetic Zava Forward demo to its capstone baseline
ms.date: 2026-12-13
---

Refs #2783 (spec: #2781, wow tile: #2785). Synthetic data only; the demo profile only.

## Use

```bash
python3 scripts/demo/demo_session.py                 # saves a 0600 session cookie; reads the test account at runtime
export ZF_DEPLOYMENT_PROFILE=demo ZF_AZURE_RESOURCE_GROUP=ama
make demo-reset                                      # dry run, prints the report
make demo-reset ARGS="--check --consent-expiry 2026-12-21"   # cohort defaults to the 20 homes of demo-baseline.md; --cohort-file overrides
make demo-reset APPLY=1 ARGS="--out ~/demo-reset-run"   # writes before.json, after.json, report.md
```

## What it does

* Refuses unless `--target demo`, `ZF_DEPLOYMENT_PROFILE=demo`, resource group `ama` and exactly one healthy active revision at 100 percent traffic.
* Snapshots the allowlisted cases (ZF-2025-0031, 0029, 0030, 0355, and ZF-2026-0973) before any write.
* Rejects `ready`, unreviewed AI proposals on ZF-2025-0031 and ZF-2025-0029 with the reason `demo reset`. A write outside the allowlist is refused at the API seam. Ledger history (failed, disabled and stale rows) is never changed.
* Removes non-generated uploaded documents dated `2026-12-09` or later from `ZF-2026-0973` (keeping baseline generated `D1` and `D2` only) via audited `store._remove_document` in the active demo API container. Dry runs and `--check` report the count without writing.
* Re-reads, refreshes the read model (`/api/progress`; reports `absent` until the wow endpoint of #2785 exists) and writes `after.json` and `report.md` (case ids and counts only).
* Idempotent: a second `--apply` plans no writes.

Authenticated reads on the demo API can take minutes, so each request waits up to `--timeout` seconds (default 300). A transport error ends the run with exit 2 and a message instead of a traceback; re-run to verify after a failure that follows writes.

## What it cannot do

The deployed staff API has no route for these, so they are reported as manual findings with the command to run, never claimed as reset: removing the seeded Design and Consent files on ZF-2025-0031 (`demo_document_seed repair-baseline`, SQL principal; it also pins `waiting_on` to the owner), restoring owner and handoff state, the resident sensor choice on ZF-2025-0029, and the 10/10 consent mix and its expiry (`tools/demo_consent_mix.py merge-apply --window-days N --declined ... --granted ...` on a live store, which keeps other controls; `apply` replaces all of them). `--prune-retry-events` is accepted and reports that nothing is deleted.

Exit codes: 0 baseline met, 1 drift (dry run or check), 2 refused, 3 applied with manual items left.

## Build commit on the demo images

The check row `build commit` fails with `commit=unknown` when the API image was built without the commit. Build the images with `python3 tools/build_demo_images.py --image api --image resident-demo --image live-simulator` from a clean tree (it passes `--build-arg ZF_BUILD_COMMIT=<40 hex>` and tags `demo-<sha12>`), or add `--build-arg "ZF_BUILD_COMMIT=$(git rev-parse HEAD)"` to a manual `docker build -f src/api/Dockerfile src`. Then push in the trapped registry window and roll the revision as for any demo deploy. The commit shows in the container log as `build: commit=<sha>`. A tag such as `298956f74` alone does not set it.
