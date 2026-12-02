---
title: Issue 2740 live plan
description: Plan to make every saved regulatory reference openable
ms.date: 2026-12-02
---

* [x] P1 Wire the Read saved document button into `regulatorySources` (lookup and alerts panels).
* [x] P2 Serve every register source on `/api/law/documents`; delete `DISPLAYABLE_SOURCES`.
* [x] P3 Accept ordinals of four or more digits in the reader pattern.
* [x] P4 Regression tests: all grounded ids pass the reader, lookup panel wiring, route serves non-grounded source, ordinal width.
* [x] P5 Run targeted tests, mypy, ruff; update browser check; commit.

Validation tier: FULL by basis (src change, but no security control, deployment or dependency change; the document route authorisation scope widens, so it is classified security-sensitive). The brief forbids `rpi-checks.py --all`; targeted checks only, the coordinator runs gates.
