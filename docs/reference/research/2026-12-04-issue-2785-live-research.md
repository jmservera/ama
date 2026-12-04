---
title: Issue 2785 live proof of the grant-blocked figure (2026-12-04)
description: Live read and browser evidence for the synthetic grant-blocked tile, with a per-criterion proven and unproven table for the demo
ms.date: 2026-12-04
---

Refs #2785. Scope: synthetic desktop demo, live app `ca-cutover-test-demo-api`, image `185285d3a`, read-only. Follows the [2026-12-03 note](issue-2785-grant-blocked-figure-2026-12-03.md), which left live visibility, the screenshot and the 2781 dependency unproven. No source change was needed; no Azure resource was created or changed.

## Evidence (2026-12-04, signed in as the staff test user, credentials not printed)

* `GET /api/stats` returned HTTP 200 with `grant_blocked`: 140 homes, GBP 636,300, 70 need design, 140 need consent, 0 unpriced, label "Synthetic indicative value for the demo, not a grant award." A second read returned identical values. Saved in [stats-grant-blocked.json](2026-12-04-issue-2785-live-evidence/stats-grant-blocked.json).
* `GET /api/cases/ZF-2025-0031`: open, funding Draft ready (not Confirmed), documents EPC, Other and Survey, so Design and Consent are missing and the home meets the blocked definition in `insights.grant_blocked`.
* The Overview page rendered "GBP 636,300 of grant blocked by 140 homes waiting on consent or design evidence" with the synthetic label: [screenshot](2026-12-04-issue-2785-live-evidence/overview-grant-blocked-tile.png).
* The Dec 3 seed figures (148 homes, GBP 687,100) differ from the live figures, as that note predicted: the live store has moved since seeding, so the baseline needs no memorised number.
* `src/core/tests/test_grant_blocked.py` passes locally.
* Defect found: none in code. The demo runbook still said no blocked-grant figure existed; corrected in [runbook](../../capstone/demo/runbook.md).

## Per-criterion table

| Criterion (from issue text) | Status | Basis |
|---|---|---|
| Figure defined: GBP X blocked by N homes waiting on consent or design evidence | Proven | Definition in `insights.grant_blocked` and the 2026-12-03 note |
| Smallest view/endpoint/tile added if the build could not show it | Proven | One stats field and one card |
| Deterministic | Proven | Unit tests (2026-12-03) and two identical live reads |
| Includes ZF-2025-0031 | Proven | Live case read meets the blocked definition |
| Labelled synthetic | Proven | Label in payload and rendered card |
| Visible on the live demo | Proven | Screenshot and live API read |
| Depends on 2781 | Proven | `docs/capstone/demo/demo-baseline.md` exists and is merged |
| Separate PR | Proven | Merged earlier as part of #2788 batch (commit 22de5901d0) |
| Owner approval of the synthetic GBP schedule | Unproven | Values are invented; no recorded owner approval |
| Finance-approved allocation meaning | Unproven | Out of demo scope; figure is indicative only |
| Not read on panel day | Unproven | Live N and X will drift; re-read before 14 Dec 2026 |
