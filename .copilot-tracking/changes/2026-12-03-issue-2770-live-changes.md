---
title: Issue 2770 live changes
ms.date: 2026-12-03
---

Tier: focused (documentation only). No source, workflow, dependency, Dockerfile or deployment change; no Azure resource created or changed; `rpi-checks.py --all` not run.

## Files

* `docs/reference/research/issue-2770-live-2026-12-03.md` and `issue-2770-live-2026-12-03/alerts-panel-zf-2025-0031.png`: live evidence and gate analysis.
* `docs/reference/README.md`, `docs/reference/log.md`: index row and log entry.

## Validation

* Live: `GET /api/law/alerts` (zero alerts, coverage unknown), `GET /api/law/cards`, `GET /api/law/sources`, `POST /api/law/checks/ZF-2025-0031`, `GET /api/me` (rule_roles empty), as the test user, output without secrets.
* Playwright on the live case page: panel text and 0 checkboxes.
* Local: `src/core` `test_rule_engine` and `test_rule_engine_schema_current` 34 OK; `src/api` `test_rule_alerts` 7 OK.
* Not run: hosted CI (nothing pushed).

## Per-criterion table

| Criterion | Status | Reason |
| --- | --- | --- |
| C1 alerts visible for homes | Unproven | Zero alerts live. Needs an active card with a check, a reviewed source and rule roles; each is an owner action (see research note) |
| C2 synthetic and labelled | Proven in code; unproven live | Label rendered by the panel and cards; no live alert to show it |
| C3 AI alert help demonstrable | Unproven | Needs an alert and the `regulatory_chat` role; test user has none |
| C4 plain panel, no plain-language checkbox | Proven | Playwright: 0 checkboxes; source has none |
| C5 no break of existing behaviour | Proven for this change | No source change; 41 existing tests pass |
