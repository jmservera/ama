---
title: Issue 2782 live changes
ms.date: 2026-12-03
---

Synthetic demo only. Refs #2782. Tier FULL (src/core changed); targeted checks only, CI is the gate.

## Code changes

* `src/core/.../demo_document_seed.py`: `repair_baseline` also pins `waiting_on` to the case owner, keeps the old value under `demo_baseline_pin` and audits with reason `demo baseline reset`.
* `tools/demo_consent_mix.py`: `merge_plan`, `merge_apply` and CLI `merge-plan` and `merge-apply`; other controls stay, the window only grows.
* `scripts/demo/check_demo_baseline.py`: mix counts the 20 spec homes; AI suggestions count only ready, unreviewed proposals.
* `scripts/demo/reset_demo_baseline.py`: `X-ZF-CSRF: 1` on writes with bodies.
* Tests extended in the three existing test files; README, index, log and baseline-fix doc updated.

## Live changes (allowlisted ids only)

* 0031: seeded Design and Consent removed, `waiting_on` set to the owner.
* 0029 and the cohort: consent set via `set_home_consent`, controls merged, window end 2026-12-21T12:50Z; 274 non-cohort controls unchanged.
* No change to roles, network, spend, release limits, telemetry or ledger history.

## Validation

* `src/core` `test_demo_document_seed`: 10 pass. `tools/test_demo_consent_mix.py`: 9 pass. `scripts/demo` tests: 23 pass. ruff format and check clean on changed files. `src/core` mypy: 3 errors, identical before and after my change (telemetry stubs, device_provision).
* Live check after: 32 PASS, 1 FAIL (job-live-simulator digest, out of scope), 6 BLOCKED.
* Hosted CI and exact-head review not yet observed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| 0031 checklist EPC and Survey only | Proven | after-check PASS |
| 0031 waiting on Aadi Kapoor | Proven | after-inspect and dry run `ok` |
| 0031 zero AI suggestions | Proven | after-check PASS (check fixed) |
| 0029 sharing withheld | Proven | after-check PASS; inspect `declined` |
| Cohort 20, 10 granted and 10 declined | Proven | after-check PASS; inspect controls |
| Consent expiry on or after 2026-12-21 | Proven by SQL job only | inspect policy end; check row BLOCKED, no API |
| assistant_events prune | Unproven | append-only ledger table; not possible without defeating the ledger |
| CSRF header fix | Proven locally | code and test run; not exercised live |
| Before and after recorded | Proven | `docs/capstone/demo/baseline-fix-2026-12-03.md` |
| Hosted CI | Unproven | not pushed |
