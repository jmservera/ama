---
title: Issue 2783 demo baseline reset, live read-only proof
description: Per-criterion evidence for scripts/demo/reset_demo_baseline.py and make demo-reset, with a read-only live dry run on the demo deployment
ms.date: 2026-12-03
---

Refs #2783 (spec #2781 is absent from the repo; wow tile #2785). Synthetic demo only. Retrieved 2026-12-03 about 11:35 UTC against `ca-cutover-test-demo-api` in resource group `ama`, signed in through Playwright as the Retrofit Programme Manager test account (credentials never printed). Only GET routes and `az containerapp revision list` were used; `--apply` was not run.

## Assumptions

* `docs/capstone/demo/demo-baseline.md` does not exist, so baseline values come from the issue text and `docs/capstone/demo/runbook.md`: ZF-2025-0031 has EPC and Survey but no Design or Consent file, owner and next action Aadi Kapoor, an overdue Offered handoff to Miguel Garcia; zero unreviewed AI proposals on 0031 and 0029; 0029 sensor choice not granted; 0030 and 0355 sensors fresh; cohort of 20 homes with 10 granted and 10 declined; consent expiry after 14 Dec 2026 (target 21 Dec).
* "0 AI suggestions" means zero `ready` unreviewed proposals. The proposals table is an append-only ledger, so failed, disabled and stale rows stay as history.
* The 20 cohort home ids are not in the repo; the script takes `--cohort-file`.

## Live dry run (exit 1, drift found, nothing written)

Full output: `live-dry-run.md` in the external evidence directory. Observed drift:

| Entity | Observed | Script classification |
| --- | --- | --- |
| ZF-2025-0029 proposals | 3 ready, unreviewed | fixable (reject, reason `demo reset`) |
| ZF-2025-0031 proposals | 3 ready, unreviewed | fixable |
| ZF-2025-0031 Design, Consent files | present (demo document seed) | manual: `demo_document_seed revert` |
| ZF-2025-0031 waiting on | Helen Marsden (owner Aadi Kapoor) | manual: no API route |
| ZF-2025-0031 handoff | Offered to Miguel Garcia, due 2026-10-16, unconfirmed | ok |
| ZF-2025-0029 sensor choice | granted | manual: resident app |
| ZF-2025-0030, 0355 sensors | ok and fresh | ok |
| Cohort mix | not readable without home ids | manual |
| Consent expiry | 2026-12-04 (control expiry) | manual: `tools/demo_consent_mix.py apply --window-days N` |

## Per-criterion table

| Criterion (issue text) | Status | Evidence |
| --- | --- | --- |
| Dry-run default, `--apply` writes | Proven (unit, live dry run) | `test_dry_run_writes_nothing_and_reports_drift`; live run wrote nothing |
| `--target demo` required | Proven (unit) | `test_refuses_without_target_profile_group_or_with_a_rollout` |
| Refuse unless `ZF_DEPLOYMENT_PROFILE=demo` and resource group `ama` | Proven (unit) | same test |
| Allowlist abort | Proven (unit) | `test_allowlist_is_enforced_at_the_write_seam` |
| `before.json` snapshot before writes | Proven (unit) | `test_only_ready_unreviewed_proposals...` checks the three output files |
| Idempotent | Proven (unit, fake) | `test_second_apply_is_idempotent`; not proven live |
| No rollout in progress | Proven (unit, live read) | guard test with fake `az` output; live guard passed (one healthy revision at 100 percent) |
| Reject rehearsal artifacts via API with reason `demo reset` | Proven in unit with fake; unproven live | `--apply` is reserved for the coordinator; the 409 retry is covered by `test_revision_race_is_retried_once_from_a_fresh_read` |
| Expire rehearsal artifacts | Unproven | no staff API route to expire; ledger history is never changed |
| Reset ZF-2025-0031 | Partly proven | proposals fixable; documents, owner and waiting on reported as manual (no API route) |
| Uncheck ZF-2025-0029 choices | Unproven | live shows the choice granted; only the resident app or `set_home_consent` can change it; reported as manual |
| Sensor consent mix and expiry after 14 Dec | Unproven | no API; script prints the `demo_consent_mix.py` command; that tool gained `--window-days` with a unit test |
| Optional `--prune-retry-events` | Proven as a no-op note | `test_prune_retry_events_never_deletes` (ledger history must not be deleted) |
| Refresh wow read model | Unproven | `/api/progress` is reported `absent` until #2785 lands |
| Run check (`--check`) and after.json | Proven (unit); live dry run shows drift exit 1 | exit codes 0, 1, 2, 3 |
| Case ids only in logs; no secrets | Proven (unit) | `test_report_and_snapshots_carry_no_cookie_or_names` |
| `make demo-reset` | Proven by file review; not run through make live | `Makefile` |

## Follow-ups

* Add a store-backed companion (SQL principal) for documents, owner, resident choice and consent expiry so `--apply` can reach a fully met baseline.
* Record the 20 cohort home ids in the spec when #2781 lands.
