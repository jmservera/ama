# Issue 2769 live r8 changes

Tier FULL (src web change); the coordinator owns the full receipt. `rpi-checks.py --all` not run. The src change applies the Quality evidence fold from sibling local commit 268cfb62ce (unmerged, not on this base).

## Changes

* `src/api/src/zava_forward/api/web/ops.js`: Quality evidence form inside a closed native details "Record evidence for a measure", kept open once opened.
* `src/api/checks/case_journey_browser_check.py`: `open_evidence` helper opens the fold before filling.
* `src/api/tests/test_quality_decisions_ui.py`: unit test for the closed fold.
* Evidence: `docs/reference/research/2026-12-05-issue-2769-live-r8/` (probe, before/after JSON, screenshots), evidence note round 8, knowledge-base log.

## Validation

* Pass: 222 tests (quality_decisions_ui, accessibility_baseline, content_standard, workbench, role_screens, chat_isolation, chat_panel, chat_consent_boundary), 1 skipped; mypy in src/api; ruff check and format.
* Pass: `checks.case_journey_browser_check` (91 axe scans, 0 violations, 200% zoom reflow, focus visible).
* Live: Quality 615 to 462 words; other tabs unchanged (Blockers 896, Resident 662, AI 682 before, 113 after with count unavailable).
* Not run: full api discover, telemetry suites, workbench browser check, rpi-checks --all.

## Designer agent review (hve-core-all:ux-ui-designer, 4 screenshots)

Ranked: Blockers boilerplate and repeated owner/reason block; AI repeated disclaimers and six request buttons; Resident merge intros, drop repeated "Waiting for resident" labels and empty Versions column; Quality collapse five identical unverified lines; History cap at latest 5. Wording: "role-owned review queue", "synthetic exercise rules", version strings. Accessibility: keep blockers and safety content visible, contrast of pale banners, small disclosure targets. Routed as follow-ups.

## Per-criterion table

| Criterion | Status | Evidence and reason |
| --- | --- | --- |
| C1 UX UI designer agent review | Proven (executed) | Review above; further cuts routed. |
| C1 design-taste-frontend skill | Unproven | Skill is for public pages, not app screens (repo guidance); not applied. |
| C2 Less text in case tabs | Partly proven | Quality 615 to 462 live; earlier rounds cut Overview, History, Resident, Blockers. Blockers 896, Resident 662, AI 682 still wordy. |
| C3 Plain language, Fluent 2, WCAG | Partly proven | content_standard and accessibility_baseline pass; 91 axe scans 0 violations; native details. Designer flags jargon wording, not fixed. |
| C3 Assistive-technology testing | Unproven | Excluded by owner decision 2026-11-18. |
| C4 Tested live with demo user | Proven for deployed build and local JS on live data | Probe outputs; the change is not deployed (no push). |
| C5 No break to chat relaxations, telemetry, isolation | Partly proven | Chat isolation, panel, consent tests pass; telemetry suites not run. |

## Routed follow-ups

Blockers and AI disclaimer consolidation; Resident label cleanup; jargon rewording; deploy and re-measure.
