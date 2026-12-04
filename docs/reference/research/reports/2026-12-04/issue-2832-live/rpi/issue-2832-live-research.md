---
title: Research, issue 2832 live rebase
ms.date: 2026-12-04
---

Disposition: executed. Planning Readiness: Ready.

* Base `origin/main` c0f2f65f30 holds #2828, #2830, #2831, #2835. Deployed image `c0f2f65f3` equals main (revision 0000337), so live proof of those fixes is possible.
* Cherry-pick of `ab23271c7e` conflicts in runbook, demo-baseline, speaker script, validation.json, README and `check_demo_baseline.py`. Code conflicts are additive (both sides kept).
* Main's Executive Hook rows 2, 4 and 5 are locked by `tools/test_capstone_pitch_docs.py` (manual checklist, "only if verified", recorded deadline). Only row 1 (map route) and row 3 (law entry) take this task's changes.
* #2831 replaced "Show these as a list" with a numbered marker picker (5 clicks) and made map and list counts agree (46 = 46); the old "14 of 71" wording is stale.
* #2828 live: 6 of 6 runs one call, generative, `CT-` id, 10 and 5 working days, no "24 hours".
* Gap check still uncertain live; ZF-2025-0031 still has two extra files.
* Speaker script embeds the runbook; regenerate with the builder, then update validation.json runbook and script hashes.
