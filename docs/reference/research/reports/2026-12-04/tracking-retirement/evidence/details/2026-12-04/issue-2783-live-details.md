---
title: Issue 2783 plan details
ms.date: 2026-12-04
---

Phase 1: in `rollout_in_progress`, the tuple of accepted `runningState` values gains `ScaledToZero`; `Activating` and unhealthy states still refuse. Test builds a fake revision list for both.
Phase 2: note `docs/reference/research/2026-12-04-issue-2783-demo-baseline-reset-live.md`, README index paragraph, log entry.
Phase 3: `cd scripts/demo && python3 -m unittest test_reset_demo_baseline test_check_demo_baseline`; ruff format and check with `--isolated --line-length 100`.
