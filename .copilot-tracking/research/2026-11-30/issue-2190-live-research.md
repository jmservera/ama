---
title: Issue 2190 research, 2026-11-30
ms.date: 2026-11-30
---

## Scope

Re-verify the three gate flake fixes at head 25b617e12c. History: docs/reference/research/issue-2190-live-*.md. Research disposition: reused plus re-run. Planning Readiness: Ready.

## Findings

* Flake 1 (log interleaving): `python3 -m unittest test_rpi_checks` from `tools/`, 138 tests OK.
* Flake 3 (218 timeout): `-k rai_release_readiness_api_218`, 5 tests OK (51 s). Shutdown hang tests (`ShutdownDoesNotHangTests`), 2 OK. `test_employee_chat_settle`, 6 OK.
* Flake 2 (`late_success`): the browser check (`python3 -m checks.employee_chat_browser_check --axe /tmp/axe-4.10.3.min.js --out <dir>` from `src/api`) failed 7 of 7 runs at line 301, `expect(note).to_be_hidden()`, with `#chat-demo-disclaimer` visible. Not `late_success`: the check never reaches it. Introduced by #2611 (35196fd704), which added a hover tooltip. Cause hypothesis: after `launcher.click()` the pointer still rests where the new warning sign renders, so `.chat-widget-warning:hover` shows the note. To verify in Implement by moving the pointer away.
* This is a deterministic gate failure in the same check, so it blocks reproducing flake 2 and is fixed here.
