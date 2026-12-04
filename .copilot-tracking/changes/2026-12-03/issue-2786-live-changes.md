---
title: Changes for issue 2786
ms.date: 2026-12-03
---

Tier: focused (docs only, no src, workflow or gate change). Hosted CI is the gate; `rpi-checks.py --all` not run.

## Files

* `docs/capstone/demo/runbook.md`: exact opening line; Reset and check section; AI-forward row 7 (resident draft, edit, Send opens the Outlook compose deeplink; conditional on #2771).
* `docs/capstone/pitch/speaker-script.md`: builder output only (`pwsh tools/capstone/Invoke-Capstone.ps1 -Action Build`), which also picks up one runbook sentence the earlier copy lacked.
* `docs/capstone/source/validation.json`: `speaker_script_sha256` and `runbook_sha256` refreshed.
* `docs/capstone/demo/baseline-fix-2026-12-03.md`: appended full-cycle section; 2782 content kept.
* `docs/reference/research/issue-2786-live-2026-12-03.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Validation

* `python3 -m unittest tools.test_capstone_pitch_docs`: 21 tests OK.
* Live check and reset dry run run read-only; the session cookie was deleted. Nothing applied.
* Not run: hosted CI, full gate, apply, re-check.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Reset and check section in runbook | Proven | runbook diff |
| Opening line exact | Proven | runbook Executive Hook; builder output |
| Speaker script only via builder | Proven | unedited builder copy; test passes |
| Resident draft, edit, Send deeplink beat | Written, not demonstrated | #2771 open and not in source or image |
| Dated full-cycle report | Partly proven | check and dry run recorded; apply and re-check unproven by instruction |
| Owner decisions recorded | Proven | runbook section, report, research note |
| Prune of assistant_events | Approval recorded; not actioned | script flag deletes nothing; needs a code issue |
| Live baseline met | Unproven | 6 FAIL, 5 BLOCKED on 2026-12-03 |
| Dependencies 2782 to 2784 | Proven | commit 22de5901d |
