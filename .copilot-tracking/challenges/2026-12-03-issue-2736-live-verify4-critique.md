---
title: Issue 2736 verify4 critique
ms.date: 2026-12-03
---

Critique executed once. Verdict: proceed.

* Risk: relaxing the other-case or length thresholds to stop the withhold would weaken isolation on a guess. Disposition: rejected; the colliding field is unproven, so only the diagnostic changes.
* Risk: a diagnostic that adds field paths could leak data. Disposition: paths are key names only, never values, and pass through the redaction filter as short tokens. Applied, with a test that the value is absent from the log.
* Risk: a test with `assertLogs` bypasses the redaction filter, which is how the previous diagnostic shipped unreadable. Disposition: the new test installs the redaction and asserts the line stays readable. Applied.
