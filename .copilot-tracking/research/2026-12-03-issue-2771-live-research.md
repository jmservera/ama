# Research: issue 2771 resident email draft and Send Email (2026-12-03)

Disposition: executed (reuse of recorded sibling-branch evidence, re-verified here). Planning Readiness: Ready.

## Issue

Draft with AI on the Resident tab returns a generic template. Wanted: case-grounded content (what we need to do, what the resident may provide, what the contractor or reviewer needs ready) and a Send Email button opening the Outlook compose deep link (encoded) in a new window through client-side JS. A human sends; nothing auto-sends. The issue body has no ticked checklist, so the acceptance criteria AC1-AC7 are derived from its text (draft content, link, new window/noopener, no auto-send, no extra resident data, tests, live test).

## Evidence

* Baseline on `b7403a68d5`: `app.js` Draft with AI at the `message` task shows a plain textarea only; no Outlook link anywhere in `src/api/src/zava_forward/api/web/`.
* Sibling branch `test/resident-email-live-20261203T085704Z` (commit `fe5c570c45`) holds a candidate fix with local Playwright proof and a live baseline (old build returns the generic 209-character template, no button). Its src diff applies cleanly to this base and is re-validated in this task.
* Constraint found by that run: `ai_prompts.PROMPTS["message"]` is hash-frozen by held-out evaluation, so steering goes in the facts block, not the prompt.
* Deploying to the demo is a coordinator action; owner brief here forbids production changes, so live behaviour of the new build is not provable by this task.

## Decision

Apply the candidate src patch, rerun the relevant suites, and record a per-criterion table with live items marked unproven.
