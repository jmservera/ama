# Issue 2769 live r11 changes

Tier FULL (src web change); the coordinator owns the full receipt. `rpi-checks.py --all` not run. Local commit only, nothing pushed or deployed. Applies the src and test parts of unmerged sibling commits 658e78b352 (AI tab fold) and 403f5972f2 (Resident authority fold); 321d3f1b70 (safety wording trim) deliberately not applied (critique).

## Changes

* `src/api/src/zava_forward/api/web/assistants.js`: AI tab shows the first three waiting suggestions; the rest sit in a closed native details with a count.
* `src/api/src/zava_forward/api/web/panels.js`: Resident representative authority intro shortened; scheduling, safe-contact and retention rules moved into a closed native details "Authority, safe contact and retention rules" (name chosen after the designer review so the fold says what it holds). No rule removed.
* `src/api/tests/test_case_journey.py`: test for the AI fold.
* Evidence: `docs/reference/research/2026-12-07-issue-2769-live-r11/` (probe, before/after JSON, screenshots), evidence note round 11, knowledge-base log.

## Validation

* Pass: 261 tests (case_journey, accessibility_baseline, content_standard, chat_isolation, chat_panel, chat_consent_boundary, quality_decisions_ui, role_screens, safety_panel_ux), 1 skipped; after the summary rename 97 tests (accessibility, content standard, role screens, case journey) pass.
* Pass: 26 tests (reference_read_telemetry, screen/ux design traceability, epic149 traceability).
* Pass: mypy in src/api; ruff check and format on the changed test.
* Browser: `checks.case_journey_browser_check` ran to the end with PASS lines for 200% zoom reflow and focus visible on all tabs (only the output tail was read; no FAIL file in the output directory).
* Live (demo, ZF-2025-0031, desktop 1440x900): Resident 662 to 639 words with local JS routed over live data; Quality 462, History 237, Overview 117 unchanged. Blockers 782 before and 565 after vary with live data, not with this change. AI tab reads "count unavailable" (113 words) because the demo AI backend does not return proposals, so the AI fold is proven by unit test only.
* Not run: full api discover, workbench browser check, rpi-checks --all.

## Designer agent review (hve-core-all:ux-ui-designer, Resident before/after screenshots)

Ranked: page chrome above tab; measures table repeats "Waiting for resident / Needs human review" per row; jargon intro "Read-only resident decisions"; fold hides rules (summary renamed here); fold needs visible focus and 24px target (native details, axe and focus checks pass); "Resident-update commitment" dense. Remaining items routed.

## Per-criterion table

| Criterion | Status | Evidence and reason |
| --- | --- | --- |
| C1 UX UI designer agent review | Proven (executed) | Review above, findings applied (summary name) or routed. |
| C1 design-taste-frontend skill | Unproven | Skill is for public pages, not app screens (repo guidance); not applied. |
| C2 Less text in case tabs | Partly proven | Live: Overview 140 to 117, History 260 to 237, Quality 615 to 462 (earlier rounds, deployed), Resident 907 to 639. Blockers (data-dependent 565 to 782 words) and AI tabs still wordy; AI fold not live-measurable. |
| C3 Plain language, Fluent 2, WCAG | Partly proven | content_standard and accessibility_baseline pass; case journey browser check axe, zoom, focus PASS; native details. Designer-flagged jargon wording left routed. |
| C3 Assistive-technology testing | Unproven | Excluded by owner decision 2026-11-18. |
| C4 Tested live with demo user | Proven for deployed build and local JS on live data | Probe JSON and screenshots; change not deployed (no push). AI tab not exercised live. |
| C5 No break to chat relaxations, telemetry, isolation | Proven by tests | chat isolation, panel, consent suites and reference_read_telemetry pass; no live telemetry query run (no change to telemetry code). |

## Routed follow-ups

Measures table status repetition; Blockers boilerplate; jargon rewording of Resident intros; deploy and re-measure the AI tab once the demo AI backend returns proposals.
