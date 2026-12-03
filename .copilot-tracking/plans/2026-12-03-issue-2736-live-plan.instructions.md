---
title: Issue 2736 live plan
ms.date: 2026-12-03
---

Tier: FULL for source change (no `rpi-checks.py --all` run by this worker; the coordinator runs gates). Classification basis: edits `src/core` chat reply checks.

* [x] Phase 1: failing regression tests (stub model, no network)
* [x] Phase 2: fix `scope-changed` re-query mismatch
* [x] Phase 3: fix echoed standard identifiers and the adjective "complete" in unsupported-claim check
* [x] Phase 4: targeted core and api tests, mypy, ruff
* [x] Phase 5: review and commit

Details: [details](../details/2026-12-03-issue-2736-live-details.md). Critique: [critique](../challenges/2026-12-03-issue-2736-live-critique.md).
