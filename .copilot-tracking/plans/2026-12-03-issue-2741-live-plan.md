---
title: Issue 2741 plan - record-matched citations
description: Plan for surfacing record-matched sources as briefing citations
ms.date: 2026-12-03
---

* [x] Phase 1: `briefing_items` sets `citation_basis` and promotes record matches to `citations` under the critique rules. Details: [details](../details/2026-12-03-issue-2741-live-details.md).
* [x] Phase 2: `app.js` labels record-matched sources and hides the duplicate list.
* [x] Phase 3: unit tests (core logic, store path, UI guard) and the live-verify research note with per-criterion table.
* [x] Phase 4: targeted core and api tests, ruff; commit locally.

Tier: FULL applies (src change), but no `rpi-checks.py --all` by brief; coordinator runs gates.
