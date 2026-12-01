---
title: Issue 2601 live plan
ms.date: 2026-12-01
---

Tier: focused (documentation only; no src, workflow, dependency or infrastructure change). Basis: the criteria are proven live with no defect to fix.

* [x] Phase 1: live Playwright proof and research note (done).
* [ ] Phase 2: update docs/capstone/demo/runbook.md (rows at lines 96, 101, 680, 795), docs/capstone/source/validation.json blocker entry.
* [ ] Phase 3: regenerate docs/capstone/pitch/speaker-script.md with `pwsh tools/capstone/Invoke-Capstone.ps1 -Action Verify`; run `python3 -m unittest tools.test_capstone_pitch_docs`.
* [ ] Phase 4: knowledge-base index and log entries; changes record with per-criterion table; single review; commit.

Details: [details](../details/2026-12-01-issue-2601-live-details.md).
