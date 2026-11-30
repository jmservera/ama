---
title: Issue 2190 changes, 2026-11-30
ms.date: 2026-11-30
---

## Changes

* `src/api/src/zava_forward/api/web/chat-widget.css`: demo notice anchored to the header and width `min(22rem, 100%)` (it overflowed the viewport).
* `src/api/checks/employee_chat_browser_check.py`: pointer moved away before the focus-only hidden assertion.
* `docs/reference/research/issue-2190-live-20261130-note.md`: evidence note.

Tier: FULL (src changed); `rpi-checks.py --all` not run (coordinator-owned). Validation: see the note. The first attempted fix (a pointer move before the first hidden assertion) did not help and was replaced; the debug prints were removed.

## Per-criterion table

| Criterion | Proven? | Basis |
| --- | --- | --- |
| Flake 1 reproduced or explained, fixed, regression test | Proven | 138 tests pass |
| Flake 3 explained, fixed, regression test | Proven | 5 tests pass |
| Flake 2 `late_success` explained and fixed | Explained and fixed; regression test unproven | Timing race, no deterministic test; 6 of 6 runs pass |
| No check relaxed | Proven | Diff review |
| Browser check failing at head (new) | Fixed | 7 failures before, 6 passes after |
| Hosted CI, complete local gate | Unproven | Coordinator-owned; not pushed |
