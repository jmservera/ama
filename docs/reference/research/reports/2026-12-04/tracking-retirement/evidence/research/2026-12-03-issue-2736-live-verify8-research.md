---
title: Issue 2736 verify8 research
ms.date: 2026-12-03
---

Research disposition: executed (opened). Scope: live verification of PR 2758 on revision `ca-cutover-test-demo-api--0000320`, then the sibling angles from `docs/reference/research/issue-2736-alert503-2026-12-03.md` (other GET write transactions, long SQL lock holder).

Planning Readiness: Ready. Public note: `docs/reference/research/issue-2736-live-verify8-2026-12-03.md`. Scripts and raw outputs (no credentials): `~/.local/share/ama/live2736v8/`.

## Live findings (test user, Playwright, desktop)

* Revision 0000320 serves 100% of traffic, image tag `35a1ec080`.
* Case pages ZF-2025-0122, 0148, 0001 and 0010, two loads each from 07:36 UTC: every `GET /api/law/alerts?case=...` returned 200, with no non-2xx and no "Rule alert service unavailable" text. The panel's "Coverage: unknown" is the normal no-rules wording, not the failure message.
* App Insights since 07:32:30Z: zero 5xx requests.
* Chat safety question on 0122 and 0148: answered, three "Read saved document" buttons. Clicking one returned `GET /api/law/documents/...` 200 and opened the reader.
* My Cases briefing: `GET /api/briefing` 200 with sources, but 26 s because it queued on the write lock.
* `invoke_agent` spans present for briefing, general, employee-assistant, quality-evidence, funding-evidence, gap-check, read-document and stock-prioritisation; one failed on a model call.
* Multi-agent funding and quality question: withheld on both cases, two runs each. One phrasing fails the typed reference contract (`reason=reference-contract`, repair attempted); another is blocked by the isolation citation gate (`scope=other-case match_len=6`, path `document_history.n.reason`). Neither is caused by the lock; a scan of 80 case payloads found only the value `new` at those reason leaves, so the 6-character collision is not reproduced from stored data.

## Sibling angles

* Other GETs with write transactions: `GET /api/assistants` (`registry`), `GET /api/assistants/simulation/quality` (`authorize_user`) and the assistant detail route open `transaction()` and so take the `zavaforward_write` applock (15 s wait). `listing()` and proposals already read first. `GET /api/briefing` also writes (audit, recommendations, staff); it is larger and recorded as a follow-up.
* Lock holder: request-less `db.transaction` spans over `assistant_allowance,assistant_events,assistant_releases,assistant_schedule,assistant_tasks` run back to back for 1.5 to 4 s, with one of 17.7 s at 07:35:59. They are the proactive scanner (`ZF_ASSIST_PROACTIVE=1`, interval 60 s, size 20) and workers. The scanner takes one transaction per case and `_due`/`_adopt` write the schedule, so it cannot move outside the lock without redesign. The 17.7 s holder is not individually attributable.
* One failed `db.transaction` of 15.04 s ("could not take the write lock") belonged to the 26 s briefing, which still returned 200.

## Decision

Fix the three assistant GET routes with the existing read-first pattern (read connection plus `rel.read_only()`, locked fallback when work was skipped or a demo admission write is needed). Record the briefing, scanner and chat-withhold items as follow-ups.
