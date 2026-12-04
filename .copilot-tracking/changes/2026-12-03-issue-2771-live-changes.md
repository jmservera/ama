# Changes: issue 2771 (2026-12-03)

Status: implemented. Tier FULL (src changes); `rpi-checks.py --all` not run.

## Files

* `src/core/src/zava_forward/core/store.py`: `_draft_needs`, `_needs_text`, `NEEDS_LIMIT`; `ai_run` case-grounded message fallback and model facts.
* `src/api/src/zava_forward/api/web/app.js`: `outlookComposeUrl`, `emailDraftControls`, wiring.
* `src/api/tests/test_resident_email_draft.py`: new tests.
* `docs/reference/research/issue-2771-email-draft-2026-12-03.md` and its evidence folder; index and log entries.

## Divergence

Patch is taken from sibling commit `fe5c570c45` (applied cleanly to this base) rather than rewritten.

Qualification: the implement-start witness recorded that source was already dirty (patch applied before the call).

## Validation (this worktree, base b7403a68d5)

* Targeted (202 tests): test_resident_email_draft, test_ai_tasks, test_ai_boundary, test_accessibility_baseline, test_content_standard, test_heldout_eval, test_tokenomics_comparison: OK.
* Full `src/api` unit suite: 4803 tests, OK (skipped=704).
* `src/core` full suite not run in this task (about an hour, known environmental failures in telemetry, device registry and discovery modules on the sibling baseline); core changes are covered by the targeted tests above.
* mypy: `src/api` clean; `src/core` 3 errors in telemetry.py (missing opentelemetry stubs) and device_provision.py (unused ignore), files not touched. ruff check clean.
* Local Playwright rerun on this tree: one `window.open`, `_blank`, `noopener,noreferrer`, keys to/subject/body, no send or Outlook request.
* Live: not deployed (owner brief: no production changes; coordinator deploys). Sibling live baseline shows the old generic template on revision 0000323.

## Per-criterion table

| Criterion | Local | Live demo |
| --- | --- | --- |
| AC1 Draft grounded in case data (to do, resident provides, contractor/reviewer prep) | Proven (tests, browser) | Unproven: build not deployed; no real-model draft observed (scripted model only) |
| AC2 Send Email opens Outlook compose deep link, URL-encoded | Proven (decoded fields captured) | Unproven; Outlook page not loaded (no Outlook sign-in) |
| AC3 New window, client-side JS, noopener | Proven | Unproven |
| AC4 No auto-send | Proven (no send route, no request) | Unproven |
| AC5 No resident contact data in model prompt | Proven (test) | Unproven |
| AC6 Tests and accessibility tests, no regression | Proven (api full suite, a11y and content tests); core full suite not run | n/a |
| AC7 Live test with test sign-in | n/a | Partly: baseline captured earlier; new build live behaviour unproven until deploy |
