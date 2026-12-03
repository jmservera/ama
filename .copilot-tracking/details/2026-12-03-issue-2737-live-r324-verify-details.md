---
title: Phase details for the issue 2737 live verification
description: Steps, evidence locations and validation for the docs-only live verification
ms.date: 2026-12-03
---

## Phase 1: live checks

* Confirm the active revision with `az containerapp revision list`.
* Playwright sign-in as the test user (credentials read at runtime); ask the safety and multi-agent questions on ZF-2025-0122 and ZF-2025-0148; screenshot each.
* Capture the six staff grounding questions through authenticated HTTP, prepare with `run_staff_grounding.py prepare`, register evaluator, run with `gpt-6.2-sol`, fetch results, delete throwaway resources.
* Query Log Analytics for withhold and dispatch log lines and App Insights spans.

## Phase 2: record

* `docs/reference/research/issue-2737-live-verify-r324-2026-12-03.md` and its evidence folder; index entry in `docs/reference/README.md`; entry in `docs/reference/log.md`.

## Phase 3: close

* Per-criterion table in the changes record; one review; commit with `Refs #2737`.
* Validation: link check of the new note, secret scan of the evidence folder, `git diff` review.
