---
title: Issue 2741 live plan - My Cases briefing
description: Plan to remove the greeting item, add per-item sources and open-case links, and check content against case data
ms.date: 2026-12-02
---

## Overview

Research: `.copilot-tracking/research/2026-12-02-issue-2741-live-research.md`. Details: `.copilot-tracking/details/2026-12-02-issue-2741-live-details.md`. Tier FULL basis: `src/` code changes (the coordinator runs the gate; this task runs targeted tests, mypy and ruff only, and never `rpi-checks.py --all`).

## Phases

* [ ] Phase 1: prompt and facts (`src/core/.../ai_prompts.py`, `store.briefing` facts line).
* [ ] Phase 2: `ai_tasks.briefing_items` and its use in `store.briefing` (AI and rules statements).
* [ ] Phase 3: UI per-item open-case links and no-checked-source message (`src/api/.../web/app.js`, `style.css` if needed).
* [ ] Phase 4: regression tests (core and api), ruff, mypy, accessibility and content-standard tests, refresh the scenario recipe hash only if a browser-check script changes (none planned).
* [ ] Phase 5: research note with per-criterion evidence in `docs/reference/research/`, index and log entries, changes record, review.

## Decisions

* The briefing stays advice: no change to ranking, review states or the `verified` flag semantics.
* No live redeploy (not authorised for this task); the live "after" state is reported as unproven.
