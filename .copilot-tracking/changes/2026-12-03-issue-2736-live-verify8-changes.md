---
title: Issue 2736 verify8 changes
ms.date: 2026-12-03
---

Refs #2736. Tier FULL (src change; gate left to the coordinator).

## Changes

* `src/core/src/zava_forward/core/assistants.py`: `authorize_user`, `registry` and the detail view read on their own connection and take the write lock only when a release revocation was skipped or a demo admission must be recorded.
* `src/core/tests/test_assistants_get_no_write_lock.py`: no write transaction for registry and authorize_user; locked repeat for a demo admission. One test fails without the fix.
* Validation: 2 new tests pass; 281 api assistant tests pass (90 skipped); 45 related core tests pass except pre-existing `test_demo_runs_from_this_worktree_without_inputs` (fails without the change); ruff clean; mypy at the 3 baseline errors.
* Research note `docs/reference/research/issue-2736-live-verify8-2026-12-03.md`, screenshots in `docs/reference/research/2026-12-03-issue-2736-live-verify8/`, index and log entries.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| PR 2758 merged, revision 0000320 live at 100% | Proven | `az containerapp revision list`, image tag `35a1ec080` |
| No `GET /api/law/alerts` 503 across case-page loads | Proven | 8 loads on 4 cases, all 200; zero 5xx in App Insights since 07:32:30Z |
| No "Alert coverage unknown: Rule alert service unavailable" in the UI | Proven | Page text checked on every load; screenshots |
| Chat safety question | Proven | Answered on ZF-2025-0122 and 0148 |
| Chat multi-agent question | Unproven, failing | Withheld on both cases (`reference-contract`; isolation `match_len=6`); not lock-related; follow-up |
| My Cases briefing | Proven with a defect | `GET /api/briefing` 200 but 26 s on the write lock |
| Read saved document | Proven | `GET /api/law/documents/...` 200, reader opened |
| `invoke_agent` spans | Proven | Eight agent names in App Insights |
| Sibling GET write transactions | Fixed in code for assistants registry, simulation/quality and detail; `GET /api/briefing` open | Diff and tests; live check needs a deploy |
| Long SQL lock holder | Partly proven | Scanner and workers identified from request-less `db.transaction` spans; the 17.7 s holder is not individually attributable; no code change |
