---
title: Issue 2190 critique, 2026-12-01
ms.date: 2026-12-01
---

Critique executed once. Verdict: proceed.

* A test asserting the tooltip is hidden after a focus move is the exact race, so it must hold the pointer over the sign to show the failure mode, then move it away. Applied.
* The test must load the shipped stylesheet, not a copy. Applied.
* No check is relaxed; only a test file is added. Tier FULL only if `src` changes; the test lives under `src/api/tests`, so run `src/api` tests, mypy and ruff.
