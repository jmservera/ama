---
title: Issue 1288 live critique
ms.date: 2026-11-29
---

Critique executed once on the final candidate plan. Verdict: proceed with changes applied directly.

* Retry only the write-lock error on MSSQL; every other failure stays fail-closed (a blanket retry could mask a real schema fault). Applied.
* Log type, cause class and SQLSTATE only, never driver text (privacy). Applied.
* Do not alter the role-withheld text path: its cause is unproven, so a change would be a guess. Recorded as follow-up, not implemented.
* No claim of live proof for criteria 4 and 8; no tick or closure. Applied.
* Live env revert is part of done. Applied.
