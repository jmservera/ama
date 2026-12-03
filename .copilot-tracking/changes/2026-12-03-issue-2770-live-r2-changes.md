---
title: Issue 2770 live r2 changes
ms.date: 2026-12-03
---

Tier: focused (documentation and evidence only). No source, workflow, dependency, Dockerfile or deployment change; no Azure resource created, changed or deleted; no live write; `rpi-checks.py --all` not run. Implementation started with this record and finished with the files below.

## Files

* `docs/reference/research/issue-2770-live-r2-2026-12-03.md`, its folder (`probe_api.py`, `probe_alerts.py`, `api-probe.json`, `live.json`, `live-alerts-panel.png`).
* `docs/reference/README.md`, `docs/reference/log.md`: index row and log entry.

## Validation

* Live (revision 329): alerts, cards, sources API probe; Playwright on case `ZF-2025-0031`.
* Local: `src/core` `test_rule_engine` and `test_rule_engine_schema_current` 34 OK; `src/api` `test_rule_alerts` 7 OK.
* Not run: hosted CI (nothing pushed).

## Per-criterion table

| Criterion | Status | Reason |
| --- | --- | --- |
| C1 alerts visible for homes | Unproven | 0 alerts, coverage unknown; cards have no active check, all 16 sources unreviewed, test user has no rule roles; each fix is an owner action |
| C2 synthetic and labelled | Proven in code; unproven live | Labels exist in source; no live alert to display one |
| C3 AI alert help demonstrable | Unproven | Needs an alert and the `regulatory_chat` role |
| C4 alert panel plain, no checkbox | Proven | Playwright: 0 checkboxes in `#regulatory-alerts` |
| C5 existing behaviour intact | Proven for this change | No source change; 41 existing tests pass |
