---
title: Issue 2768 research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

Evidence note: [issue-2768-live-2026-12-03.md](../../docs/reference/research/issue-2768-live-2026-12-03.md). Findings F1 to F8 there are the research result.

Key points

* The dominant failure (264 rows `financial-held`) was fixed by #2737 and is live; no new holds in the last two hours.
* Listing order by hash id buries ready rows among permanent failed and disabled history (real defect, F7).
* History cannot be deleted (F6), so demo data repair is limited to ordering plus new healthy rows.
* Open: malformed model replies (F4), release admission for three capabilities (F5), fresh ready demo set.

Applicable gates: src change in `src/core`, so tier FULL minus `rpi-checks.py --all` (coordinator runs gates).
