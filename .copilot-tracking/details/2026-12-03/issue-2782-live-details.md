---
title: Issue 2782 live details
ms.date: 2026-12-03
---

1. `src/core/src/zava_forward/core/demo_document_seed.py`: `repair_baseline` also sets `waiting_on` to the case owner when it differs, stores `demo_baseline_pin` with the original value and appends an audit row with reason `demo baseline reset`.
2. `tools/demo_consent_mix.py`: pure `merge_plan` plus `merge-plan` and `merge-apply` modes (flags `--window-days`, `--declined`, `--granted`).
3. `scripts/demo/check_demo_baseline.py`: spec cohort list; `ready` unreviewed proposals only.
4. `scripts/demo/reset_demo_baseline.py`: `X-ZF-CSRF: 1` on bodies.
5. Live: job scripts in `docs/reference/research/issue-2782-live-apply-2026-12-03/`.
