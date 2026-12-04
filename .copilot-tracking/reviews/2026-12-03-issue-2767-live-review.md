---
title: Issue 2767 review
ms.date: 2026-12-03
---

Review executed once on the final local diff. Outcome: conformant for the local scope, with two criteria unproven by design (C1c, C6).

## Checks

* Seed is idempotent, synthetic only, marked and revertible; output is counts only.
* Upload path schedules work and returns at once; the worker catches errors and stores fixed failure text, so no model output or exception text reaches the UI.
* New route is staff only and returns 404 without case access.
* Web guidelines: the live region has `role="status"` and `aria-live="polite"`; polling stops when nothing is pending and aborts on route change; ellipsis uses the real character; text is plain language.
* Gate commands on live paths were not run; no secrets in artifacts.

## Routed follow-ups

* Run the seed on the live demo and redeploy once the owner authorises it.
* Consider SSE instead of 3 s polling if load matters.
