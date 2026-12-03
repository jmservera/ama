---
title: Issue 2771 live verification on revision 0000331
description: Live Playwright check of the resident email draft and Send Email on the demo, one chat round, App Insights spans and the staff grounding eval, with a per-criterion proven and unproven table
ms.date: 2026-12-03
---

Scope: the synthetic demo only, desktop only, Live Azure authorised for resource group `ama` (owner decisions of 2026-11-18). Refs #2771. No source file changed. Credentials were read at runtime and are not recorded. Follows [the implementation note](./issue-2771-email-draft-2026-12-03.md).

## Method

* Container app `ca-cutover-test-demo-api`, revision `ca-cutover-test-demo-api--0000331`, active, 100 percent traffic, Healthy.
* Playwright (Chromium, 1440 by 900) signed in through Entra as the Retrofit Programme Manager test user (Aadi Kapoor). Script: [live_verify.py](./2026-12-03-issue-2771-live-verification/live_verify.py); redacted output: [live-verify.json](./2026-12-03-issue-2771-live-verification/live-verify.json).
* Staff grounding eval followed `src/agents/evals/staff-grounding-guide.md` in a throwaway virtual environment outside the repository; capture script [sg_capture.py](./2026-12-03-issue-2771-live-verification/sg_capture.py). The evaluator version registered for the run was deleted afterwards and no other Azure resource was created.

## Findings

### Resident tab, Draft with AI, edit, Send Email on ZF-2025-0031

* Draft with AI returned a 662-character draft with the three headings "What we need to do", "What you may need to give us" and "What the contractor or reviewer will need ready", built from the case record (next step and owner, proposed works, visit times, the works decision, signed consent, the missing Design document, access arrangements). Screenshot: [01-draft-with-ai.png](./2026-12-03-issue-2771-live-verification/01-draft-with-ai.png).
* The response is labelled "Template draft, not approved", `source` `template`, `model` null. The model was not called: the envelope reads "Release admission denied: no approved release matches (approved, unexpired release record). Owner: RAI task owner not appointed (OQ-017)". App Insights agrees: two `invoke_agent message` spans, `zf.model.kind` none, `zf.failure.reason` template-fallback, no tokens. So the live draft is the deterministic, case-grounded draft, not model prose. A model draft needs an approved release record for the `message` task, which is a human governance step and was not attempted here.
* The officer edit (an added line containing `&` and `?`) stayed in the textarea.
* Send Email: one native button. Clicking it made one `window.open` call, target `_blank`, features `noopener,noreferrer`, to `outlook.cloud.microsoft.com/mail/deeplink/compose` with query keys `subject` and `body`. The body held all three headings and the edit, and `%26` shows the ampersand was encoded. The popup then redirected to the Outlook sign-in, so the final popup URL was not the compose URL. Nothing was sent: the page made no non-GET request after the click, and the status line reads "Outlook opened in a new window with this draft. Nothing is sent until you press Send there." Screenshot: [02-after-send-email-click.png](./2026-12-03-issue-2771-live-verification/02-after-send-email-click.png).
* The `to` key is absent for this case because it records no resident email address; the `to` parameter is therefore not exercised live (the local run in the implementation note covers it).

### Chat and App Insights (30 minutes after the run, includes the six eval chats)

* Six chats (five skill lenses and general, no case) ran through `/api/chat`: five answers and one abstention (SG-004), all HTTP 200, 2 to 4 citations on each answer.
* `AppDependencies` in the last 30 minutes: `invoke_agent employee-assistant` 103, `general` 94, `chat` 26, `briefing` 13, `funding-evidence` 5, `quality-evidence` 2, `message` 2, `works-resident-coordination` 2, `assessment-preparation` 1, `stock-prioritisation` 1; zero failed and zero `AppExceptions`. Generative spans carry tokens (13 of 13 briefing, 12 of 12 generative employee-assistant); rule spans carry `zf.model.kind` rule with none. Files: [app-insights-30m-1.txt](./2026-12-03-issue-2771-live-verification/app-insights-30m-1.txt), [app-insights-30m-3.txt](./2026-12-03-issue-2771-live-verification/app-insights-30m-3.txt). The window also holds other agents' traffic.

### Staff grounding eval

* Judge `gpt-6.2-sol`, evaluator `zava-staff-reference-grounding` version 9, evaluation `eval_135fb3f120204ef89dafb764c3bb3ce0`, run `evalrun_8feb09d3e2144c28a062470cd5ae632e`: 2 of 6 passed (SG-001 and SG-003), 4 failed, 0 errored. The baseline in `staff_grounding_typed_reassessment_v1.json` is 2 of 6, so the result is no worse. Summary: [staff-grounding-summary.json](./2026-12-03-issue-2771-live-verification/staff-grounding-summary.json).
* Failures: SG-002, SG-005 and SG-006 on source entailment and citation fidelity; SG-004 abstained and failed case-reference separation. SG-003 now passes again, unlike the 2026-12-03 run on revision 0000313.
* Qualifications: live HTTP capture with one sample per item from a non-deterministic nano model, not the byte-identical harness capture of the baseline; one ordinal-date string ("26th June 2019") was masked in both fields to pass the postcode scanner; the pass set matches the baseline but one run does not prove stability.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| AC1 Draft grounded in case data (to do, resident may provide, prepare) | Proven live for the deterministic draft; model draft unproven | Three headed parts from case facts on ZF-2025-0031. Model path blocked by release admission (no approved `message` release), a human governance step |
| AC2 Send Email opens the Outlook compose deep link, URL-encoded, new window, client-side | Proven live up to the popup request | `window.open` capture of host, path, keys, encoding and features. The compose page itself needs an Outlook sign-in the test user lacks; `to` not exercised (no email on the case) |
| AC3 No auto-send | Proven live | No non-GET request after the click; status text states a human sends |
| AC4 No resident personal data beyond the case | Proven locally (earlier note); live not re-proven | The draft names the resident from the case record, as the case card does |
| AC5 Tests and accessibility | Proven locally (earlier note); not re-run, no source change | Person-run assistive-technology testing is out of scope for the demo |
| AC6 Existing behaviour unchanged (chat, telemetry) | Proven live for chat and telemetry | Six chats answered or abstained cleanly; spans present with zero failures; isolation not re-tested |
| AC7 Live test with the test sign-in | Proven | Sign-in, tab, draft, edit, click, one eval run on revision 0000331 |
| Staff grounding no worse than 2 of 6 | Proven for this sample | 2 of 6, equal to the baseline |

## Follow-ups (not implemented)

* Approve a release record for the `message` task (RAI task owner, OQ-017) so Draft with AI can use the model, then repeat this check to prove model-written content.
* Give a demo case a resident email address, or test `to` locally only, to exercise the `to` parameter live.
