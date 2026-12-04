---
title: Issue 2770 live research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

Evidence: [docs/reference/research/issue-2770-live-2026-12-03.md](../../docs/reference/research/issue-2770-live-2026-12-03.md) (live API probes, Playwright proof, gate analysis, per-criterion table). Code read: `rule_engine.py` (alerts, run, _publish, citation_eligibility), `rulecards.py` (seed, propose, approve, activate), `lawstore.py` (no review path), `server.py` (_rule_alerts, rulecards routes, chat gating), `chat.js` (regulatoryAlertsPanel).

Finding: four gates (card version with a check, active approved card, reviewed source, staff capability) stop any alert; each is an owner action. No code defect found.
