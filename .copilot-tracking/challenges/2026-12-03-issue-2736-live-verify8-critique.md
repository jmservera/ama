---
title: Issue 2736 verify8 critique
ms.date: 2026-12-03
---

Critique executed once on the final candidate. Verdict: proceed with direct amendments.

* Risk: a read-only first pass could skip a release revocation, so a GET would show an assistant that should be revoked. Mitigation: `rel.read_only()` records skipped revocations; any skip repeats the pass under the write transaction, as `listing()` already does.
* Risk: in the demo profile `admission` writes an admission when denied, which read mode would silently omit. Mitigation: record those capabilities and repeat under the lock.
* Risk: `authorize_user` on a read connection could differ from `authorize` on a write one. Mitigation: `authorize` only reads the roster; no write path is touched.
* Amendment: the detail view follows the same skipped-then-locked fallback.
* Out of scope, recorded as follow-ups: `GET /api/briefing` writes, the proactive scanner lock holding, and the multi-agent chat withholds.
* Tests: a read-only GET takes no write transaction; a skipped revocation or a demo admission still takes the locked path.
