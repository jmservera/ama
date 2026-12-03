# Plan: issue 2771 (2026-12-03)

1. Apply the case-grounded draft (`Store._draft_needs`, `_needs_text`, `ai_run`) in `src/core`.
2. Add `outlookComposeUrl` and `emailDraftControls` and wire them in `app.js` `aiRun` and `kind`.
3. Add `src/api/tests/test_resident_email_draft.py`.
4. Validate: targeted tests, accessibility and content standard tests, mypy, ruff, local Playwright proof, full `src/api` and `src/core` suites sequentially.
5. Record a per-criterion proven/unproven table. Tier FULL (src changes); never run `rpi-checks.py --all`.
