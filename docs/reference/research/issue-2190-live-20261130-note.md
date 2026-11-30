---
title: Issue 2190 employee chat check failing since the hover notice, 2026-11-30
description: Re-verification of the three gate flake fixes at 25b617e12c and a deterministic overflow defect found while reproducing late_success.
ms.date: 2026-11-30
---

Scope: issue #2190, synthetic DEMO, desktop only. No Azure resource read or changed; secrets not used. Earlier notes: [2026-11-27](./issue-2190-live-20261127T081316Z-note.md), [2026-11-26](./issue-2190-live-20261126T062859Z-note.md).

## Evidence

* `python3 -m unittest test_rpi_checks` (tools): 138 tests OK. `test_rai_release_readiness_api_218`: 5 OK. `ShutdownDoesNotHangTests`: 2 OK. `test_employee_chat_settle`: 6 OK.
* `python3 -m checks.employee_chat_browser_check --axe <pinned axe 4.10.3> --out <dir>` from `src/api` (Chromium via Playwright) failed 7 of 7 times at head 25b617e12c. It never reached `late_success`.
* Two defects from #2611 (hover notice), found by debug output of element geometry and hover state:
  * Check: `sign.hover()` left the pointer on the sign, so the notice stayed visible after the question input took focus (assertion `to_be_hidden`).
  * Product CSS: the notice was anchored to the sign, whose box sat at x=989 in a frame spanning 752 to 1264. The 352 px notice ended at x=1341, past the frame and the 1280 px viewport, so the geometry assertion (`box.right <= frame.right`) failed correctly. A real user could not read the end of the notice.

## Change

* `src/api/src/zava_forward/api/web/chat-widget.css`: the header is the positioning context; the notice is `min(22rem, 100%)` wide from the header's left edge.
* `src/api/checks/employee_chat_browser_check.py`: `page.mouse.move(0, 0)` before the focus-only hidden assertion. No assertion removed or loosened.
* After both: 6 of 6 runs pass. `test_accessibility_baseline`, `test_content_standard`, `test_employee_chat_settle` (54 tests), `test_chat_panel` (80, 1 skipped), `ruff format/check` and `mypy` (src/api) clean.

## Criteria

| Criterion | Verdict | Basis |
| --- | --- | --- |
| Flake 1 (`_classes_executed` interleaving) reproduced or explained, fixed with test | Proven | Earlier notes; 138 tests pass now |
| Flake 3 (218 timeout) explained, fixed with test | Proven | Earlier notes; 5 tests pass now |
| Flake 2 (`late_success`) reproduced or explained, fixed with regression test | Explained and fixed earlier; no deterministic regression test (timing race). Unproven as a test | Settle tests pass; 6 of 6 browser runs pass after the new fix. Option-count race likewise |
| No check relaxed | Proven | Diff adds one pointer move and a CSS fix; no assertion, timeout or skip changed |
| New: browser check failing 7 of 7 at head | Reproduced, root-caused, fixed | Runs above |
| Hosted CI and complete local gate | Unproven | Coordinator-owned; nothing pushed |
| Live Azure or deployed proof | Not applicable | Local harness; the CSS change is not deployed to the demo apps |
