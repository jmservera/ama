---
title: Issue 2736 briefing request-path writes research
ms.date: 2026-12-03
---

Goal: find SQL writes on the GET /api/briefing path and avoid them without changing briefing content, prompt text or sources.

Research disposition: executed. Planning Readiness: Ready.

## Findings

* The issue body names no acceptance criteria and no tick boxes (read with `gh api repos/jmservera/ama/issues/2736`; the verify8 follow-up text is not in the repository). The criteria used are the owner's brief: find the writes, avoid them without changing content, add a regression test, keep tests and ruff green, test live.
* `Store.briefing` (`src/core/src/zava_forward/core/store.py`) answers a repeated GET from `_briefings` with no SQL work. A probe on the SQLite-backed SQL store (counting `BEGIN IMMEDIATE`, INSERT, UPDATE and COMMIT) showed 0 statements for a cache hit.
* A cache miss (first GET per user, or any GET after the case version moves) took three separate write transactions:
  1. `ai_release_denied` audit (`release_block`), only while no approved release exists; repeats are already cached by `_briefing_denial_unchanged` (issue #2320).
  2. The comparison record plus its `ai_record` audit, committed by `ai_tasks.add_record` through `store.save()`; this is the AI record the governance model requires and stays.
  3. A second, audit-only transaction for the `ai_run` line that `briefing` wrote after `run_text_task` returned, outside `store.lock`, so `SqlStore.audit` committed it at once with `_audit_immediate`. It repeats facts already in the record and costs one more write-lock acquisition on a GET.
* Item 3 is the avoidable write: the `ai_run` audit can be queued under the lock before `add_record` saves, so one transaction commits both.

## Live evidence

* ca-cutover-test-demo-api revision 0000320, test user, Playwright sign-in (credentials read at runtime, not printed): three GET /api/briefing calls returned 200 in 82, 65 and 69 ms with source `ai` and 463 characters (`briefing-live.json`, `briefing-live.png`). These are cache hits and show the existing no-write read path.
* The fix cannot be deployed for the demo because pushing is forbidden, so the live app runs code without the change. The saved audit rows per miss are proven by the SQL-store regression test only.

Evidence files: `docs/reference/research/2026-12-03-issue-2736-briefingwrites/`.
