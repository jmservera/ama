---
title: Issue 2741 critique - record-matched citations
description: One final-candidate critique of the plan
ms.date: 2026-12-03
---

Critique executed once. Verdict: proceed with changes (all applied).

* C1 Promoting matches may read as AI-checked claims. Applied: only statements with no model citation and no unresolved flag are promoted; `citation_basis` labels the origin; UI note says the AI did not cite them and a match does not prove correctness.
* C2 Duplicate display (citations plus matched list). Applied: UI hides the separate matched list when basis is `record_match`; `matched_sources` field is kept so existing consumers and tests are unchanged.
* C3 Top-level `verified` could drift. Applied: no change to `verified`, `citations` or the review record; a test asserts `verified` stays false.
* C4 Withheld values. Verified: `finish` filters statement `citations`; no new path.
* C5 Frozen prompt and release hash. Applied: no prompt edit; freeze tests run.
