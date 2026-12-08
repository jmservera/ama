# Details: issue 2771 live (2026-12-08)
* store.py around line 2008: replace "Write the email around the three lists below, in that order, and mention only" with "Write the email around the three lists below, in that order, with a short paragraph for each of the three and none left out, and mention only".
* test_resident_email_draft.py line 64: add assertIn("none left out", prompt).
* Evidence: docs/reference/research/2026-12-08-issue-2771-live-reproof/.
