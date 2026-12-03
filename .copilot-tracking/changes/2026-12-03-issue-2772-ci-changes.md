---
title: Issue 2772 CI fix changes
ms.date: 2026-12-03
---

## Changes

* `src/api/tests/test_map_lazy_sensors.py`: harness gains `specialistViewHref`/`specialistViewLink` stubs and the shipped `withSpecialistView`; new test that selecting a home reveals the specialist-view button (hidden before). Existing lazy-sensor assertions are untouched.
* `src/api/tests/test_housing_resident_screen_wcag.py`: queue safety cues asserted on the unselected view, scope cues on the selected view; selected jump nav needs 1 or more links (2 or more unselected).
* `src/api/checks/employee_acceptance_check.py`: `MAP_RENDERED` ignores `a[data-specialist-view]` when comparing list labels and case hrefs.

No runtime web code changed. Tier: focused (tests and a check script only). `rpi-checks.py` not run.

## Process note

Diagnosis edits were prepared before the witness calls, then reverted and reapplied after `implement-start` (the witness qualified the HEAD comparison).

## Validation

* Chromium pair (ZF_BROWSER_TESTS=1): test_chromium_rosterless and test_chromium_map_contract OK, 26 s.
* test_map_lazy_sensors, housing WCAG, employee_acceptance_check, accessibility_baseline, content_standard, role_screens: 86 OK.
* ruff check and format, mypy: clean.
* Not run: hosted CI on the new head; full suite.

## Per-criterion table (issue 2772 criteria, as in docs/reference/research note)

| Criterion | Status in this task |
| --- | --- |
| AC1 to AC4 (selection screen, case view, links, map/list button) | Proven locally by the prior note (Playwright and screenshots); this task keeps the behaviour and aligns tests with it |
| AC5 accessibility and content tests | Proven locally: accessibility_baseline and content_standard OK here |
| AC6 screenshots | Proven locally, not live (deployed revision lacks the change; redeploy out of scope) |
| AC7 no regression (lazy sensors, map contract, employee acceptance) | Proven locally: the six failing CI tests now pass and the lazy-sensor tests keep every assertion; hosted CI unobserved; live telemetry not probed |
| Live deployed behaviour | Unproven: not redeployed (production change) |
