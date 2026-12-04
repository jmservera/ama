---
title: Issue 2771 resident email draft and Send Email evidence
description: Case-grounded Draft with AI on the Resident tab and the Send Email Outlook compose link, with local Playwright proof, the live demo baseline and a per-criterion proven/unproven table.
ms.date: 2026-12-03
---

Scope: the synthetic demo only, desktop only, owner decisions of 2026-11-18. Refs #2771. Credentials were read at runtime and are not recorded.

## What changed

* `Store._draft_needs` in `src/core/src/zava_forward/core/store.py` builds three short lists from the case record: what we need to do (stage, who the case waits on, proposed measures), what the resident may need to give us (visit times, an unrecorded decision on the works, unknown support needs, a missing signed consent) and what the contractor or reviewer will need ready (missing EPC, survey and design documents, outstanding technical sign-off labels, open safety issues by safe category, access arrangements).
* The `message` task feeds those lists to the model facts and uses them for the deterministic fallback (AI off, held or workflow-only). The steering sentence sits in the facts block, not in `ai_prompts.py`: the held-out evaluation freeze pins the `message` prompt hash (`freeze:capability_version_drift:message.prompt`), and an edit to that prompt failed 18 tests in `test_heldout_eval` and `test_tokenomics_comparison`, so the prompt was left untouched. Representative cases keep the existing staff-only fallback. The plain visit and update templates are unchanged.
* `app.js` adds `outlookComposeUrl` and `emailDraftControls`: a native `Send Email` button with a polite status line under the draft. It builds `https://outlook.cloud.microsoft.com/mail/deeplink/compose?to=..&subject=..&body=..` with `encodeURIComponent`, reads the textarea at click time and opens it with `window.open(url, "_blank", "noopener,noreferrer")`. No server route sends anything; links over 7500 characters show a message instead of opening.

## Evidence

| Evidence | Where |
| --- | --- |
| Local Playwright run on the new build, synthetic case ZF-1 | [local-proof.json](./2026-12-03-issue-2771-email-draft-evidence/local-proof.json), [screenshot](./2026-12-03-issue-2771-email-draft-evidence/local-draft-send-email.png), script [local_proof.py](./2026-12-03-issue-2771-email-draft-evidence/local_proof.py) |
| Live demo baseline (revision 0000323, image `6fd8d6f0b`, built before this change) | [live-baseline.json](./2026-12-03-issue-2771-email-draft-evidence/live-baseline.json), script [live_baseline.py](./2026-12-03-issue-2771-email-draft-evidence/live_baseline.py) |
| Unit and static tests | `src/api/tests/test_resident_email_draft.py` (8 tests) |

Local proof result (synthetic case with the address `pat+demo@example.test` set for the run): one `window.open` call, target `_blank`, features `noopener,noreferrer`, query keys `to`, `subject`, `body` in that order, `+` sent as `%2B`, an edit containing `&` and `?` round-trips through the body, no request to a send route or to Outlook from the page, the status line says nothing is sent until the officer presses Send in Outlook, and the button is a focusable native button.

Live baseline: signed in through Entra as the Retrofit Programme Manager test user, opened the Resident tab of `ZF-2025-0122`, pressed Draft with AI. The deployed build returned the generic visit template (209 characters, no three-part content) and no Send Email button. That confirms the defect on the demo and shows the live app does not yet carry this change. This session did not deploy: the owner brief forbids production changes.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| AC1 Draft grounded in case data (to do, resident may provide, prepare for contractor or reviewer) | Proven locally, unproven live | Unit tests and the local run show the three parts built from case data. The live build predates the change. The model path is proven only by the prompt content test with a scripted model; a real model output on the demo was not observed. |
| AC2 Send Email opens the Outlook compose deep link, URL-encoded, new window, client-side JS, `rel=noopener` | Proven locally | Playwright captured the call with the decoded fields; static tests pin `encodeURIComponent` and `noopener,noreferrer`. The Outlook page itself was not loaded (no Outlook sign-in for the demo test user). |
| AC3 No auto-send | Proven locally | No send route exists, the page made no send or Outlook request, the status text says a human sends. |
| AC4 No resident personal data beyond the case | Proven locally | The resident email and phone are not in the model prompt (test), the compose `to` uses the case contact address only in the browser, and the lists use document kinds, sign-off labels and safe hazard categories only. |
| AC5 Tests and accessibility tests | Proven locally | New tests plus `test_accessibility_baseline.py` and `test_content_standard.py` pass; the button is a native labelled `button` with an `aria-live` status. Person-run assistive-technology testing is out of scope for the demo. |
| AC6 Existing behaviour unchanged | Proven locally to the extent the suites cover it | `test_ai_tasks`, `test_ai_boundary` and the full `src/core` and `src/api` unit suites (see the changes record for results); chat, telemetry and isolation code untouched. |
| AC7 Live test with the test sign-in | Partly proven | Live sign-in and baseline captured; the new build is not deployed, so the live behaviour of the new feature is unproven. |
