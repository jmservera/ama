---
title: Issue 2738 plan
ms.date: 2026-12-02
---

# Plan

* Tier: FULL (src change). Local targeted tests, ruff, mypy; no `rpi-checks.py --all`.
* P1 Edit `regulatoryAlertsPanel` in chat.js: drop the plain-mode toggle and role guidance; root class `card regulatory plain-language` so explanations always show; strip "In plain words: " from alerts explanations; `regulatorySources(citations, prefix)` keeps the prefix for the lookup panel only; add one short notice "This explanation is AI generated." (class `regulatory-ai-notice`, not `notice`, so the harness `.notice` locator stays unique).
* P2 CSS: style `.regulatory-ai-notice` (muted, no motion).
* P3 Update the six affected unit tests and `regulatory_ux_check.py`; add regression tests (alerts panel has no checkbox, guidance or prefix; notice present once; lookup panel unchanged).
* P4 Run targeted tests, telemetry regression tests in src/core, ruff, mypy; local Playwright proof with screenshots; research note; commit.
See details: [details](../details/2026-12-02-issue-2738-live-details.md); critique: [critique](2026-12-02-issue-2738-live-critique.md).
