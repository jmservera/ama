---
title: Issue 2772 CI fix critique
ms.date: 2026-12-03
---

Critique executed once, verdict: proceed.

* Risk: weakening tests to pass. Mitigation: keep every lazy-sensor assertion; add a test that the selected home reveals the specialist link without new sensor reads.
* Risk: checker ignoring a broken case link. Mitigation: it still compares every non-specialist href exactly.
* Risk: hiding a real regression in the WCAG jump nav. Accepted: single link on the selected view is the designed result; unselected keeps 2 or more.
* Alternative, change app.js to emit no extra link: rejected, contradicts the issue.
All findings applied directly.
