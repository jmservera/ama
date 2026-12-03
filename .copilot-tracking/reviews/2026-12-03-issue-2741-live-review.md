---
title: Issue 2741 review - record-matched citations
description: Single post-implementation review
ms.date: 2026-12-03
---

Review executed once. Outcome: conformant locally; live proof outstanding.

* Boundary: `ai_tasks.briefing_items`, `app.js` aiBox item, `test_ai_tasks.py`, research note, index and log.
* Checked: frozen prompt untouched (diff); top-level `verified`/`citations`/review record untouched; contradicted statements are not promoted; withheld-value filtering covers the new `citations`; api 162 and core 70 tests OK; ruff and api mypy clean.
* Finding 1 (low, follow-up): `source()` in `app.js` renders record-matched citations like model ones; only the note distinguishes them. Routed to a later task.
* Finding 2 (follow-up): live after-state needs a redeploy and briefing release re-authorisation (not authorised here).
* Finding 3 (follow-up): `web-design-guidelines` source not re-fetched for a two-line web edit.
