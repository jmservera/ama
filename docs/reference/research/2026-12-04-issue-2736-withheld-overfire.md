---
title: Issue 2736 withheld over-fire on harmless reference questions
description: Cause, fix and evidence boundary for the isolation matcher that withheld reference replies on a 16-character resident.adjustment value
ms.date: 2026-12-04
---

Refs #2736. Synthetic demo only; no live Azure change was made.

## Cause

`projection.first_withheld_value` matched any withheld value longer than 7 characters as a raw substring of the reply. `withheld_case_values` and `_out_of_scope_values` accepted every `adjustment` string of 3 or more characters. A 16-character free-text adjustment made of ordinary words therefore blocked unrelated replies (log: `reason=isolation-withheld gate=reply scope=own-case match_len=16 field=resident.adjustment`). The log carries the length and field only, so the live value was not recovered and is not recorded here.

## Fix

* Whole-word matching for every value that starts and ends with a letter or digit.
* Values made only of ordinary reference vocabulary (for example `energy efficient`) are no longer withheld; a digit or any other word, such as `large print only`, keeps the value withheld.
* `chat_isolation.REFUSAL` and `chat_panel.WITHHELD` now say to check the case card or ask the data owner.

## Evidence

* New `src/core/tests/test_withheld_overfire_2736.py`: 3 of 4 tests fail on the old code and all 4 pass now.
* Passing: `test_data_protection`, `test_live_report_withheld_scan`, API `test_alert_chat_visit_consent_boundary_215` and `test_quality_sensors` (219 tests), agents chat and staff-grounding tests (103 tests).
* Full `src/core` run: 57 failing or erroring test entries, all in `test_device_registry_azure`, `test_telemetry` and `test_discovery_assistant_demo` (Azure SDK and installed-command environment); none touches projection or chat isolation. They were not re-run on the base commit.
* Offline staff_grounding measurement: none of the 30 expected replies contains any of five plausible 16 to 20 character adjustment values, so old and new both withhold 0 of 30. This shows no regression; it does not reproduce the live over-fire.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Find the value | Unproven | The live value is not in logs or the repository; only length 16 and the field are known |
| Fix the matcher with a regression test | Proven | Tests above |
| Real leak protection tests stay green | Proven | Targeted suites above; full core failures are unrelated |
| Withheld notice gives a manual route | Proven | Test asserts both notices |
| Measure with the 30-case staff_grounding eval | Unproven | The scored eval needs live replies and a paid Foundry judge; only the offline check above was run |
| Live demo no longer over-fires | Unproven | The fix is not deployed; deployment is outside this task |
| Round-6 7 of 7 withheld cases pass | Unproven | Needs deployment and a live round |
