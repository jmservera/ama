---
title: Issue 2782 final details
ms.date: 2026-12-03
---

* Step 3: add `spec_cohort(path)` that reads the line `The cohort is these 20 homes:` of `docs/capstone/demo/demo-baseline.md` and expands `ZF-2025-NNNN, NNNN and NNNN`; `--cohort-file` still wins; a missing spec leaves the old `not read` finding.
* Step 4: one paragraph, no new tooling.
* Step 5: live writes only through the script's allowlist; evidence under `docs/reference/research/issue-2782-final-live-2026-12-03/` (ids and counts only).
