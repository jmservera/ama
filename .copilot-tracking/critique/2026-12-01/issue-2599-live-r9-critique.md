---
title: Issue 2599 r9 critique
ms.date: 2026-12-01
---

Executed once on the final-candidate plan. Verdict: approve with conditions, applied.

* The goal is satisfied by evidence, not code; any pruning, cap raise or reconcile relaxation would weaken the audit control and is rejected (issue guardrail).
* A non-blocked reading must show `status` counted or insufficient with non-null metrics and a screenshot of the 24 h table; a falling count alone is not proof.
* If the window does not clear within the poll cap, record the criterion as unproven with the measured trend; do not extrapolate as fact.
* Live is read-only; nothing is created in Azure, so no cleanup is needed.
