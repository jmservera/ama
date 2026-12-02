---
title: Issue 2710 live plan
description: Plan for employee chat UX changes
ms.date: 2026-12-02
---

## Phases

* [ ] P1 chat-widget.js: header toolbar (title, About details, Size details, Close icon), Escape closes open panel first, sources rendering with `sources` entries carrying `label`, nested full-text disclosure.
* [ ] P2 chat-widget.css: toolbar, overlay panels, icon close, focus ring.
* [ ] P3 chat.js: `sourceLabel()`; send flow clears the box at submit, restores and announces on failure.
* [ ] P4 Update affected tests and browser checks.
* [ ] P5 Run test_accessibility_baseline, test_content_standard, chat tests; Playwright proof of all criteria into a research note under docs/reference/research/.
* [ ] P6 Changes record with per-criterion table, review, commit locally.

Details: `.copilot-tracking/details/2026-12-02-issue-2710-live-details.md`. Critique: `.copilot-tracking/plans/2026-12-02-issue-2710-live-critique.md`.
