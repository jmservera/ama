---
applyTo: '.copilot-tracking/changes/2026-12-03-issue-2736-briefingwrites-changes.md'
---

# Plan: fold the briefing ai_run audit into the record transaction

Details: .copilot-tracking/details/2026-12-03-issue-2736-briefingwrites-details.md

* [ ] Phase 1: add `run_audit` to `finish` and `run_text_task`; queue the `ai_run` audit before `add_record`; pass it from `Store.briefing` and drop the separate audit.
* [ ] Phase 2: regression test counting `BEGIN IMMEDIATE` on a briefing miss (one write transaction for the record and both audits) and none on a hit.
* [ ] Phase 3: core and api targeted tests, mypy, ruff; commit locally.
