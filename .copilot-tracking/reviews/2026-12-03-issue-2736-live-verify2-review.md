---
title: Issue 2736 live verify2 review
ms.date: 2026-12-03
---

Review executed once on the final diff. Outcome: conformant with open follow-ups, no material blocking finding.

* The rules fallback after `isolation-withheld` shows only the user's permitted case facts, never the model text; `reference-contract` falls back only when completion tokens reached the output cap, which keeps the existing malformed-reply withhold test valid.
* The limitation regex is negation anchored; an unpunctuated sentence such as "it is not partial the complete standard is held" within 40 characters could still be exempted. Routed to follow-up.
* The fix is local only; live behaviour after it, the cause of live `isolation-withheld` and the 3 failed `chat` spans are unproven. Routed to follow-up.
* Validation: targeted core tests, ruff and format pass; mypy matches the environmental baseline; the full core suite did not finish within the time cap.
