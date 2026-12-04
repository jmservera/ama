---
title: Issue 2781 phase details
---

Phase 1 detail: in `gap_check._run` add `incomplete = False`; set true on `BoundSpent`, `DecisionUnavailable`, `DispatchDenied`, `InputRefused` (loop exits or skips an unanswered readable file). After items are built, if `incomplete`, map `likely missing` to `uncertain`; return `incomplete` in the result; `chat_answer` appends "Not every readable document was read, so no item is called missing."
Phase 2 tests: two-document case, second call raises `DecisionUnavailable("rate-limited")`: result proposed, no item `likely missing`, `incomplete` true. Complete read keeps `likely missing`.
Phase 3 docs: spec gap-check section, research note, changes record.
