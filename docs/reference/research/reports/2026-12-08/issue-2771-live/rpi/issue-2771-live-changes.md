# Changes: issue 2771 live (2026-12-08)
Tier: FULL for the src change (no rpi-checks --all): targeted tests, mypy, ruff. Not deployed; hosted CI not observed.
## Files
* src/core/src/zava_forward/core/store.py: model prompt asks for a short paragraph for each of the three lists, none left out.
* src/api/tests/test_resident_email_draft.py: asserts it.
* docs/reference/research/issue-2771-live-2026-12-08.md and 2026-12-08-issue-2771-live-reproof/: live proof; README index and log entries.
## Validation
* test_resident_email_draft, test_accessibility_baseline, test_content_standard: 59 OK. src/api mypy clean. ruff check on store.py clean.
* src/core mypy: 3 errors in telemetry.py (missing opentelemetry stubs) and device_provision.py (unused ignore); files untouched, environment related.
* Wider core test discovery not run (time cap); not claimed.
## Per-criterion table
| Criterion | Status | Evidence |
| --- | --- | --- |
| AC1 grounded draft, three parts | Live model draft grounded; all three parts live on 1 of 2 cases; hardening unproven live (undeployed) | live-reproof.json, unit test |
| AC2 Outlook deep link, encoded, new window, client-side, `to` | Proven live; Outlook page itself unproven (no Outlook sign-in) | window_open capture |
| AC3 no auto-send | Proven live | no non-GET after click |
| AC4 no extra personal data | No email or phone in live drafts; prompt exclusion proven locally | live JSON, test_resident_email_draft |
| AC5 tests and accessibility | Tests proven; assistive-technology testing not done (not needed for demo) | test runs |
| AC6 existing behaviour unchanged | Anonymous 401 proven; chat, telemetry, isolation not re-tested live | curl, earlier notes |
| AC7 live test with test sign-in | Proven | Playwright run |
| Owner 2026-12-03 demo flow | Proven live with model draft | as AC2 |
