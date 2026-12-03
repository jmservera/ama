---
title: Issue 2736 verify8 review
ms.date: 2026-12-03
---

Review executed once, directly, over the diff of `assistants.py`, the new test, the research note, index and log. Outcome: conformant with follow-ups.

* Read-first pattern matches `listing()`; skipped revocations and demo admissions repeat under the lock, so no stale or unrecorded state is served.
* `authorize_user` writes nothing; the registry's report call stays after the transaction as before.
* Tests: one of two fails without the change; the fallback test locks the demo-admission path. A skipped-revocation fallback is covered by the existing release tests only.
* Open work routed to follow-ups: `GET /api/briefing` writes, scanner lock holding, multi-agent withholds, live re-check after a deploy. Tier FULL: the coordinator runs the gate; no `rpi-checks.py --all` was run here.
