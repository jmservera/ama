---
title: Review of issue 2831 implementation
date: 2026-12-04
---

Execution: one worker self-review after implementation; not independent review. Outcome: conformant for the stated scope, with live acceptance routed to a later step.

Checked: diff scope, picker keyboard and Escape handling, exact count text preserved for existing browser checks, fixtures updated rather than assertions weakened, tests above.

Routed follow-ups: (1) deploy, then re-run `check_demo_baseline.py` to turn the live map rows to PASS; (2) the cited WHSHF passage relevance remains a content item, covered by a SAY line only; (3) the check finds the shared-position marker by trying each group.

Process note: an early probe's error trace printed a short-lived demo session cookie to the terminal; it is not stored in any file.
