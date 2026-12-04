---
title: Issue 2772 CI failure research
ms.date: 2026-12-03
---

## Scope

Fix hosted CI failures on PR 2778 (fix/demo-batch16, a7308d5daa). Worktree reset to that head. Research disposition: executed. Planning Readiness: Ready.

## Reproduction (local, same commands as CI)

| Failing test | Cause | Legitimate behaviour change? |
| --- | --- | --- |
| test_map_lazy_sensors (6) | Node harness slices app.js from MAP_SIGNALS; `renderList` and the map card now call `withSpecialistView` and `specialistViewHref`, which are not in the slice. ReferenceError. | No contract change. Harness needs the helper and a stub for the role-screens link builders. |
| test_housing_resident_screen_wcag textual_state_cues | The queue (safety badge, state cue) now renders only on the home selection screen; the case view no longer holds it. | Yes. Assert queue cues on the unselected view, scope cues on the selected view. |
| test_housing_resident_screen_wcag workspace_jump_nav | The selected view drops the "Choose a home" jump link, so it can have one link. | Yes. Require 2 or more when unselected, 1 or more when selected. |
| test_employee_acceptance_check chromium_rosterless and map_contract | The `rosterBound`/`displayEmailMatches` false values are asserted by the test itself; the real failure is `stages.map.passed == false`. `MAP_RENDERED` compares each `.maplist li` text and anchor hrefs, and the new "Go to specialist view" link adds text and a second href. | No contract change. The check must ignore the specialist-view link. |

The chromium tests take about 4 minutes each locally (ZF_BROWSER_TESTS=1).

## Boundary

Lazy sensor behaviour (one summary read per selected home, no bulk reads) and accessibility contracts (native links, status text) are unchanged; only harness and checker are adapted, and one test added for the new map card button. The src change is limited to tests and a browser check script under checks/; the recipe hash in scenario-manifest.json covers workbench_browser_check.py only, so it needs no update.

## Tier

Classification: src/api/checks and tests only, no runtime code, no workflow or dependency change. Focused tier (no src runtime change); the brief's FULL tier applies only to src code change, and no web UI file changes here, so the accessibility and content tests run as a courtesy.
