---
title: Issue 2785 grant-blocked portfolio figure (2026-12-03)
description: Definition, build and local evidence for the "GBP X of grant blocked by N homes" tile, with a per-criterion table and the assumptions made because the demo baseline spec is absent
ms.date: 2026-12-03
---

Scope: synthetic desktop demo. Refs #2785. Depends on #2781, whose `docs/capstone/demo/demo-baseline.md` does not yet exist, so the assumptions below stand in for it.

## Definition

* Blocked home: an open case whose funding status is not Confirmed and that lacks an available Design or Consent document (the existing `Store.EVIDENCE` checklist and `is_available_case_document`).
* X: the sum over blocked homes of a fixed synthetic schedule per measure, in GBP (`SYNTHETIC_GRANT_GBP` in `src/core/src/zava_forward/core/insights.py`). The build holds no per-home grant amount, so this is an indicative demo value, labelled "Synthetic indicative value for the demo, not a grant award."
* N: the count of blocked homes. The read is deterministic: no clock, no randomness, and no write path.
* Surface: `grant_blocked` in the existing staff-gated `/api/stats` response and one static card on the Overview page.

## Evidence (local, 2026-12-03)

Generator seed 20260901, as-of 2026-10-13, read through `insights.grant_blocked`: N 148 homes (148 need consent, 78 also need design), X GBP 687,100, 0 unpriced measures. ZF-2025-0031 (EPC and Survey present, Design and Consent missing, funding Not started) is counted; the test removes it and N drops by one. Tests: `src/core/tests/test_grant_blocked.py`, `test_generated_dataset.py` (18 pass), accessibility baseline and content standard (50 pass), related API tests (44 pass).

## Assumptions to confirm in the baseline spec

* The schedule values are invented for the demo and need owner approval before the panel.
* Live N and X will differ from the seed figures if the live store was edited after seeding; read them after deploy.

## Per-criterion table

| Criterion | Status | Basis |
|---|---|---|
| Figure defined | Proven | Definition above, in code |
| Smallest view/tile added if build could not show it | Proven | Build had no money figure; one stats field and one card |
| Deterministic | Proven | Repeat and reordered runs equal in tests |
| Includes ZF-2025-0031 | Proven (seed) | Test; live not read |
| Labelled synthetic | Proven | Label in payload and card |
| Visible on the live demo | Unproven | Change is not deployed; no live mutation was allowed in this loop |
| Browser screenshot | Unproven | Same reason; no local server run was recorded |
| Depends on 2781 baseline | Unproven | Spec file absent |
