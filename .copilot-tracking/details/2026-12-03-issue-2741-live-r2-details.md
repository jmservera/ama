---
title: Issue 2741 live round 2 details
description: Phase details
ms.date: 2026-12-03
---

* Phase 1: in the `for u in st.get("unresolved")` loop, `parts = [p.strip() for p in re.split(r"[,;]", u)]`; if every non-empty part is in `by_id`, add all to refs; otherwise keep `u` unresolved.
* Phase 2: briefing statement with marker `[ZF-A, ZF-B]` gets both refs, record-match citations and basis `record_match`; a marker mixing an unknown id stays unresolved.
* Phase 3: tests named in the changes record.
