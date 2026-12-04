---
title: Issue 2784 plan
ms.date: 2026-12-03
---

Tier: focused (no `src` change; new `scripts/demo` tool, `Makefile` target, one research note). Critique: [critique](2026-12-03-issue-2784-live-critique.md).

## Phases

* [x] Phase 1: `scripts/demo/check_demo_baseline.py` with pure evaluators per area, a GET-only HTTP client, a Playwright sign-in provider and the az runner reused from `tools/demo_preflight.py`; exit 0 only when all required areas PASS.
* [x] Phase 2: `scripts/demo/test_check_demo_baseline.py` for evaluators, exit-code rule and the GET-only guard; `Makefile` with `demo-check`.
* [x] Phase 3: run live read-only, record output and per-criterion table in `docs/reference/research/issue-2784-live-2026-12-03.md`, update the reference index and log.

Details: [details](../details/2026-12-03-issue-2784-live-details.md).
