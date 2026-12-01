---
title: Issue 470 live research (2026-12-01)
ms.date: 2026-12-01
---

Disposition: executed. Planning Readiness: Ready.

Issue 470 has one unticked criterion: AC4, measured full-run time before and after recorded in the PR. Criteria 1, 2, 3 and 5 are ticked and unchanged.

Evidence read: issue body and comments, `tools/rpi-gate-timing.py` (`compare`, `render_markdown`), `docs/reference/research/issue-470-live-r10-2026-11-27.md`, the 2026-11-27 review.

Findings:

* AC4 needs two passed full receipts per arm on a clean head. The brief forbids `rpi-checks.py --all`, so a local full measurement cannot be produced here.
* The only measured hosted-CI figures (comment 2026-11-24: about 1400-1840 s before, 420-520 s after) are not local full-run times.
* Code gap: `render_markdown` in `tools/rpi-gate-timing.py` prints only the whole-run span table, although `compare` already computes `group_wall_median` per arm. A PR table cannot show which groups moved.

Chosen change: render a per-group median wall table (before, after, delta) in `--markdown`, with a regression test. This is tooling that makes the AC4 PR entry reviewable; it does not satisfy AC4.
