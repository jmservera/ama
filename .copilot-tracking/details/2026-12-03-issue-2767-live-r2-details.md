---
title: Issue 2767 details, pass 2
ms.date: 2026-12-03
---

## Phase 1

File `src/core/src/zava_forward/core/doc_analysis.py`: add `STALE_SECONDS = 900`; in `view`, when state is pending and the key is not in `active`, parse `queued_at`; mark `interrupted` only if it is missing, unparsable or older than the limit.

## Phase 2

File `src/api/tests/test_doc_analysis.py`: rewrite `test_abandoned_job_is_reported_interrupted` into two tests.

## Phase 3

Run `test_doc_analysis`, the related api suites listed in the pass 1 changes record, ruff and mypy in `src/api`.
