---
title: Issue 2190 plan details, 2026-11-30
ms.date: 2026-11-30
---

## Phase 2

One-line edit after `expect(sign).to_be_visible()` near line 299: `page.mouse.move(0, 0)`. Success: 6 of 6 runs pass the check; ruff and mypy clean. Fallback if it still fails: capture `:hover` and `document.activeElement` to learn whether focus-within, not hover, shows the note.
