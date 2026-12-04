---
title: Details for issue 2786
ms.date: 2026-12-03
---

Phase 1. Executive Hook row 1 Say cell becomes exactly: "Kevin's synthetic case is missing design and consent evidence. Aadi owns the next action." Add `## Reset and check` before `## Live Preflight` with when to run, commands (`make demo-check`, `make demo-reset`, direct equivalents, `--prune-retry-events`, apply by the coordinator only), reading the report (statuses, exit codes), owner decisions. Add row 7 to the AI-forward prompts table for the resident draft and Send beat, conditional on 2771.

Phase 2. `pwsh tools/capstone/Invoke-Capstone.ps1 -Action Build -RepoRoot . -OutputDir <external>`; copy `pitch/speaker-script.md` and `questions-and-answers.md` only if changed; update `pitch.speaker_script_sha256`, `questions_and_answers_sha256` and `runbook_sha256` in `docs/capstone/source/validation.json`.

Phase 3. Report section with the check table and dry-run actions; index and log entries.
