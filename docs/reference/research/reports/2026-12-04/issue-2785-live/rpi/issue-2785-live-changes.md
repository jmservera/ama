---
title: Issue 2785 changes
ms.date: 2026-12-04
---

Changes: live note and evidence (docs/reference/research/2026-12-04-issue-2785-live-*), runbook wow-figure section corrected, index and log entries. No src change; focused tier. Live Azure: read-only; no resource created.

Validation: grant unit test passes; live GET /api/stats 200 twice with identical grant_blocked (140 homes, GBP 636,300); screenshot of the Overview tile; ZF-2025-0031 open, funding Draft ready, no Design or Consent. Hosted CI not observed (nothing pushed).

| Criterion | Status | Basis |
|---|---|---|
| Figure defined | Proven | insights.grant_blocked |
| Smallest tile added | Proven | stats field and one card |
| Deterministic | Proven | tests and two identical live reads |
| Includes ZF-2025-0031 | Proven | live case read |
| Labelled synthetic | Proven | payload and screenshot |
| Visible on live demo | Proven | screenshot, image 185285d3a |
| Depends on 2781 | Proven | demo-baseline.md merged |
| Owner approval of GBP schedule | Unproven | invented values, no recorded approval |
| Finance-approved allocation meaning | Unproven | out of demo scope |
| Panel-day value | Unproven | live figure drifts; re-read before 14 Dec |
