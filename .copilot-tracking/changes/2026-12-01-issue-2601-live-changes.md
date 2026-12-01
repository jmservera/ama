---
title: Issue 2601 live changes
ms.date: 2026-12-01
---

Tier: focused (documentation only; no src, workflow, dependency, infrastructure or security-control change). Refs #2601. The implement-start witness noted the research note was already dirty before it; the notes were written during Research.

## Changes

* Added `docs/reference/research/issue-2601-live-2026-12-01.md` with scripts, raw JSON and screenshots under `issue-2601-live-2026-12-01/`.
* Updated the sensor-sharing rows and steps in `docs/capstone/demo/runbook.md`; the `live_blockers` entry and `runbook_sha256` in `docs/capstone/source/validation.json`.
* Regenerated `docs/capstone/pitch/speaker-script.md` with `Invoke-Capstone.ps1` (Build then Verify, external output dir, copied the generated file; the question bank was unchanged).
* Added an index row and a log entry.

## Validation

* `python3 -m unittest tools.test_capstone_pitch_docs`: 19 tests OK.
* Verify action: 56 slides and notes verified.
* Not run: hosted CI (nothing pushed), rpi-checks (focused tier; `--all` forbidden).

## Live Azure

Concurrent-deploy check: `latestRevisionName` equals `latestReadyRevisionName` for resident 0000039 and API 0000271 before and after. Only writes were the test resident's consent toggles, restored to withheld. No resource created, so nothing to delete.

## Per-criterion table

| Criterion | Status | Evidence and limit |
| --- | --- | --- |
| Opt-in 200 live | Proven | 200 in three runs on revision 0000039; one revert 503 during a concurrent API deploy |
| Reflected on employee ZF-2025-0029?tab=sensors | Proven | API `ok` with 12 readings; tab screenshot of the data view |
| Revert to consent-withheld clean | Proven | 200 revert, API `consent-withheld`, fresh-load tab withheld text, box unticked after reload |
| Actual cause | Proven by timing and logs | Transient `SENSOR_WRITE_LOCK_BUSY` during a new API revision start; lock holder not read |
| Docs, speaker script, validation.json, pitch tests | Done | Tests OK |
| SQL audit row live | Unproven | No Azure SQL read made; covered by core tests |
