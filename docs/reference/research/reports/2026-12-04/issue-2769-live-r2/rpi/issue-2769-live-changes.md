---
title: Issue 2769 live r2 changes
ms.date: 2026-12-04
---

Tier FULL (src web change); the full receipt is left to the coordinator. Source edits were applied with `git cherry-pick -n 35f81472e4` before the implement-start witness (it recorded that qualification); the RPI records are this session's own.

## Changes

* `src/api/src/zava_forward/api/web/app.js`: `workSummary(work, { fold })` puts the Source and handoff Destination lines in a closed native `details` ("Record details (source, version, dates)") on the case Overview, Blockers and History tabs. Owner, reason, next action and hazard clocks stay visible.
* `src/api/checks/workbench_browser_check.py`: context equality ignores the summary label; new assertion that the three disclosures are closed.
* `scenario-manifest.json`: recipe SHA-256 updated.
* `docs/reference/research/2026-12-04-issue-2769-live/`: probe script, before/after JSON and screenshots (re-run this session, same counts).

## Validation

* Pass: `test_accessibility_baseline`, `test_content_standard`, `test_role_screens`, `test_workbench` (68); `src/core` `test_scenario_manifest`, `test_needs_inventory` (19); mypy in `src/api`; ruff check on the check script; `checks.workbench_browser_check` (new assertion passes, no FAIL seen in filtered output).
* Not run: full `src/api` unit discover, `case_view_ux_browser_check` with axe, chat/telemetry suites (earlier sibling run recorded an axe stop at a pre-existing header-link check).

## Per-criterion table

| Criterion | Status | Evidence and reason |
| --- | --- | --- |
| C1 UX UI designer agent review | Unproven | Not re-run this session; the sibling record claims one. No agent review artifact is committed. |
| C1 design-taste-frontend skill | Unproven | Skill excludes app screens; repo guidance points to the redesign skill, not applied beyond the review of this small change. |
| C2 Less text in case tabs | Partly proven | Live words: Overview 140 to 117, Blockers 919 to 679, History 260 to 237. Resident 907, Quality 615, AI 682 unchanged. |
| C3 Plain language, Fluent 2 | Partly proven | Native details with text label, no new colour; content standard and accessibility baseline tests pass. |
| C3 WCAG with assistive technology | Unproven | Person-run AT testing excluded by owner decision 2026-11-18. |
| C4 Tested live with demo user | Proven for before; after partial | Live demo data, signed in at runtime. The deployed JS is old, so "after" swaps only the local app.js; nothing deployed (no push). |
| C5 No break to chat relaxations, telemetry, isolation | Partly proven | Only web case-tab text changed; workbench browser check passes. Chat, isolation, telemetry suites and live telemetry/isolation proofs not run here. |
