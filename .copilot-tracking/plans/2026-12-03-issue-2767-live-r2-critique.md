---
title: Issue 2767 critique, pass 2
ms.date: 2026-12-03
---

Executed once on the final candidate plan. Verdict: proceed with changes; all applied directly.

* Risk: a long-stale `running` record after a restart now shows "checking" for up to 15 minutes. Accepted; the manual buttons stay available and the message is plain.
* Risk: clock skew between replicas. The limit is coarse (900 s), so skew of seconds is harmless.
* Missing `queued_at`: treat as stale so old records cannot spin forever. Applied.
* Test: replace the abandoned-job test with a fresh-pending-on-other-replica case and a stale case. Applied.
* Live proof must tolerate a 429 gap abstention and still show the summary. Applied.
