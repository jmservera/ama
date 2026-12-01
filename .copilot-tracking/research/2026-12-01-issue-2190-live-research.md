---
title: Issue 2190 research, 2026-12-01
ms.date: 2026-12-01
---

## Disposition and readiness

Research executed. Planning Readiness: Ready.

## Findings

* Flakes 1 (log interleaving in `tools/rpi-checks.py`) and 3 (218 timeout) are fixed on main with tests (prior notes, 2026-11-30 changes record).
* Flake 2 (`late_success`) settle ordering and the skills wait have tests in `src/api/tests/test_employee_chat_settle.py`.
* The 2026-11-30 fix to the demo notice (`chat-widget.css` width `min(22rem,100%)`, pointer moved before the focus-only hidden assertion at `employee_chat_browser_check.py:300`) is on main but has no regression test; the prior record lists it as unproven.
* Unmet criterion chosen: regression test for that fix, using the real stylesheet in Chromium.
