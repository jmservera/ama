---
title: Issue 2782 final critique
ms.date: 2026-12-03
---

Executed once on the final candidate plan. Verdict: proceed with amendments applied directly.

* C1 (applied): do not fix the receiver in source. A retry-in-window change needs an image build, registry window and job update, which the brief does not authorise. Record diagnosis and a follow-up.
* C2 (applied): do not claim the check's job-live-simulator digest FAIL or the 0030 stale value as fixed; both are outside the four items. Report them as remaining.
* C3 (applied): no SQL access path is assumed. Consent expiry stays BLOCKED in the check; cite the earlier SQL-job reading with its date, do not re-state it as read now.
* C4 (applied): the apply step must be a no-op when the dry run shows no drift; report that, do not force writes. Writes remain allowlisted by the script.
* C5 (applied): the default cohort read in reset is a script change (non-src): focused tier, with a unit test; no `src` change, so tier FULL is not triggered.
