---
title: Issue 2740 live critique
description: One-pass critique of the draft plan
ms.date: 2026-12-02
---

Critique executed once on the final-candidate plan (self-review, no sub-agent); verdict: Proceed with changes.

* K1 Removing the allowlist widens 2693 decision U3 (source owner confirmation unproven). Disposition: accept; the owner's request is explicit, the route stays role-gated, hash-verified and shows the saved-copy notice. Recorded as a confirmed decision and a residual risk.
* K2 A client-side list of displayable ids would drift from the server. Disposition: rejected; the server gate is removed instead, so the client needs only the id pattern.
* K3 Keep 404 for unknown sources and versions so an unknown id never gives a dead button silently. Accepted (existing tests).
* K4 Do not add a button for `reference/status`. Accepted.
* K5 Update the browser check that imported `DISPLAYABLE_SOURCES`. Accepted.
