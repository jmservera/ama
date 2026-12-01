---
title: Issue 2601 live research
ms.date: 2026-12-01
---

Disposition: executed. Planning Readiness: Ready.

Canonical note: [issue-2601-live-2026-12-01.md](../../docs/reference/research/issue-2601-live-2026-12-01.md). Findings: opt-in saves with 200 on resident revision 0000039 (#2604 retry deployed); employee Home sensors reflect it; revert to consent-withheld is clean. One 503 on a revert at 01:25 UTC coincided with a concurrent API revision start (0000271) and `SENSOR_WRITE_LOCK_BUSY`; a retry succeeded. No source defect found. Unproven: SQL audit row (no SQL read), lock-holder identity.
