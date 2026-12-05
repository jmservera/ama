# Issue 2769 live r3 changes

Tier FULL (src web change); the coordinator owns the full receipt. Full gate not run here.

## Changes

* `src/api/src/zava_forward/api/web/panels.js`: `historyFor(..., fold)`; the Resident challenge suggestion list is inside a closed native details "Show suggestions on this page"; status and Newer/Older buttons stay visible. Other history lists unchanged.
* `src/api/checks/challenge_browser_check.py`: opens the disclosure before the three suggestion clicks.
* `docs/reference/research/2026-12-04-issue-2769-live/`: probe now swaps all local web .js assets; `r3/` holds live before/after JSON and screenshots.
* Evidence note and knowledge-base log updated. Recipe SHA unchanged (only the workbench check is a recipe).

## Validation

* Pass: `test_accessibility_baseline`, `test_content_standard`, `test_role_screens`, `test_workbench` (68); mypy in `src/api`; ruff check and format on the check script.
* Pass: `checks.challenge_browser_check` modes --history, --navigation, --refresh-draft, --pending-draft (outcome passed, axe-core 4.10.3 installed in /tmp). Server log noise "law store is not loaded" is pre-existing fixture output.
* Not run: full `src/api` discover, workbench browser check, chat/telemetry/isolation suites, `rpi-checks.py --all`.

## Per-criterion table

| Criterion | Status | Evidence and reason |
| --- | --- | --- |
| C1 UX UI designer agent review | Unproven | No agent review artifact exists; not run under the demo time budget. |
| C1 design-taste-frontend skill | Unproven | Skill is for public pages, not app screens; the redesign skill was not applied beyond this small fold. |
| C2 Less text in case tabs | Partly proven | Live words before/after: Overview 140 to 117, Blockers 919 to 896, History 260 to 237, Resident 907 to 662. Quality 615 and AI tab not reduced. |
| C3 Plain language, Fluent 2 | Partly proven | Native details with text label, no new colour; content standard and accessibility baseline tests pass; axe passes in challenge browser check. |
| C3 WCAG with assistive technology | Unproven | Person-run AT testing excluded by owner decision 2026-11-18. |
| C4 Tested live with demo user | Partly proven | Live demo data, runtime sign-in; "after" swaps local JS because nothing is deployed (no push). |
| C5 No break to chat relaxations, telemetry, isolation | Partly proven | Only web list rendering changed; challenge and workbench unit checks pass. Chat, telemetry and isolation suites not run. |
