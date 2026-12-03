# Details: issue 2736

* Intent regex: `safety (rules|requirements|checks|steps|sequence|hold|stop|compliance)`, `non-compliant`, `compliance`; sits between `unblock` and `blocked`.
* `_safety`: boundary line (CHAT_BOUNDARY), open hazards or "none recorded", SAFETY_SEQUENCE rule, then `_blocked`.
* `RULES_FIRST` gains `safety`; `RULES_SOURCE_ROOTS["safety"] = ("hazards",)`.
* `blocked` regex gains `wrong` and `issues?`.
* Tests: intent routing, answer content and citations, no model call on the safety question, specialist skill keeps hazards, role-scope unchanged.
