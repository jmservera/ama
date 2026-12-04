---
title: Issue 2782 live demo baseline apply
description: Evidence, method and per-criterion proof for applying the demo baseline fix to the live demo SQL store on 2026-12-03 (issue 2782)
ms.date: 2026-12-03
---

Synthetic demo data only. Refs #2782. Owner-approved live apply, resource group `ama`, allowlisted records only. Ids only; no credentials, names or document bodies are recorded. Job scripts and raw outputs sit in [issue-2782-live-apply-2026-12-03/](./issue-2782-live-apply-2026-12-03/).

## Method

* Read-only baseline: `demo_session.py`, `check_demo_baseline.py` and the reset dry run, then a read-only SQL job (`inspect_live.py`) through `/tmp/jobrun.sh` on database `retrofit`.
* Apply: one SQL job (`apply_live.py`, built by `build_apply.py` so the branch copies of `demo_document_seed.py` and `tools/demo_consent_mix.py` run on the older deployed image). It ran `repair_baseline` and `merge_apply`.
* Verify: the same inspect job, then the check and the dry run again.
* The ledger and audit history were only appended to. Roles, network, spend, release limits and telemetry were not touched.

## Findings

* `SensorConsumer.configure` replaces all controls, so `demo_consent_mix.py apply` would have deleted 274 controls of homes outside the cohort. A merge mode (`merge-plan`, `merge-apply`) was added instead.
* The 20-home cohort is the list in `demo-baseline.md`; the check read every map home (100). It now counts the 20 only. 0355 is outside the 20 but stays granted.
* No store or staff route set `waiting_on`; `repair_baseline` now pins it to the owner with an audit row.
* The check counted a disabled proposal row as an AI suggestion; the API returns 29 disabled, failed or rejected rows and none ready.
* `assistant_events` is `APPEND_ONLY_LEDGER_TABLE` (58,776 rows before, 58,860 after, growing from live telemetry). Deleting rehearsal rows would defeat the ledger, so the prune was not run.

## Per-criterion proof

| Criterion | Result | Evidence |
| --- | --- | --- |
| Generator and seed fixed | Proven (merged earlier in #2788; extended here with the owner pin) | `test_demo_document_seed.py` |
| Test extended | Proven | seed, consent mix and check tests pass |
| Baseline-fix doc with before and after | Proven | [baseline-fix-2026-12-03.md](../../capstone/demo/baseline-fix-2026-12-03.md) |
| 0031 matches baseline live | Proven | after-check rows PASS; inspect shows `waiting_on` Aadi Kapoor, seeded docs EPC and Survey only |
| 0029 sharing withheld | Proven | check PASS (`consent-withheld`, 0 readings); inspect `0029 consent declined` |
| Cohort 20 homes, 10 granted and 10 declined | Proven | check PASS; inspect lists 21 controls with 11 granted (10 plus 0355) and 10 declined |
| Consent expiry after 2026-12-14, window to 2026-12-21 | Proven by SQL job only | inspect policy end 2026-12-21T12:50:00Z and all cohort controls; the check row stays BLOCKED (no API) |
| `assistant_events` prune | Not proven; not possible | append-only ledger table; flag stays a no-op |
| CSRF header on writes | Proven locally | `X-ZF-CSRF: 1` set on bodies; no write was sent through the HTTP route in this run |

## Evidence files

* [before-check.txt](./issue-2782-live-apply-2026-12-03/evidence/before-check.txt) and [after-check.txt](./issue-2782-live-apply-2026-12-03/evidence/after-check.txt)
* [before-dry.txt](./issue-2782-live-apply-2026-12-03/evidence/before-dry.txt) and [after-dry.txt](./issue-2782-live-apply-2026-12-03/evidence/after-dry.txt)
* [after-inspect.txt](./issue-2782-live-apply-2026-12-03/evidence/after-inspect.txt)
