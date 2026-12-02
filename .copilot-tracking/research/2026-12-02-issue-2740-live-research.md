---
title: Issue 2740 live research - Read saved document button missing
description: Cause analysis for the missing reader button on some regulatory references
ms.date: 2026-12-02
---

## Scope and disposition

* Task: issue #2740 (synthetic demo, desktop only). Research disposition: executed. Planning Readiness: Ready.
* Disclosure: first code orientation reads happened before the `research-open` call; the witness records only the call time.
* Issue has no acceptance list; criteria taken from the owner brief: C1 find the cause, C2 every grounded regulatory reference with a saved document is openable, C3 telemetry keeps working, C4 regression tests, C5 targeted tests and ruff, C6 local commit.

## Live reproduction (ca-cutover-test-demo-api, image 64b022a7f, signed in with the existing test user, no secret printed)

* Employee assistant, 9 questions across every skill and General help (stored thread). Every `reference/<provision id>` source rendered the button; the only regulatory-kind source without one was `reference/status` (no saved document exists for it: it is the grounding status record) and workflow or case-record sources. I could not reproduce a missing button on a chat citation. All ids matched the reader pattern.
* Live `/api/law/search?q=MEES` returns provisions of `mees-consultation-2025`, `mees-impact-assessment-2025`, `mees-final-impact-assessment-2026` and `mees-government-response-2026`. `GET /api/law/documents/<mees-consultation id>` returns 403 "cannot be shown in full" (allowlist), while the government response and Awaab's documents return 200.
* The Cited regulatory lookup panel and the regulatory alerts panel (`regulatorySources` in `chat.js`) list provision citations as a link to provision JSON with no Read saved document button at all, so MEES and other regulatory sources found there cannot be opened (the panel could not be driven in the headless live run: the tab content was not visible after sign-in; cause read from code).

## Findings

* F1 (cause, surfaces). `GroundingReader.button` is wired only in the assistant source list (`chat.js` to `chat-widget.js`), specialist findings (`assistants.js`) and case document references (`app.js`). `regulatorySources` (lookup and alerts) never calls it.
* F2 (cause, allowlist). `DISPLAYABLE_SOURCES` is the union of the `TOPICS` grounding sets (`reference_grounding.py`). Every other register source, including the MEES consultation, impact assessments, Awaab's phase 2 guidance and the UK GDPR adopted text, returns 403 on `/api/law/documents`, so even a wired button would fail.
* F3 (grounding keys). Chat citations are `reference/{source}@v{n}#{ordinal}` and always pass the reader pattern, but the pattern hard-codes four ordinal digits while the store formats `{i:04d}`, which widens past 9999. Latent, no current source has that many provisions (largest local ordinal is below 1000).
* F4 (200 characters). `_stored_evidence` truncates stored thread evidence ids at 200 characters; real ids are under 70 characters so it does not hide a button. `MAX_VALUE` 200 limits case-record values only. Neither is a cause.
* F5. `reference/status` has no saved document; it is not made openable. Its text is the status record already shown in full under the source.
* F6 (telemetry). The change touches no `invoke_agent` span, model or token code.
* Unproven: the owner's exact transcript is not available, so the "sources 3,4 show it" screen could not be matched one to one; F1 and F2 are the code-level causes for MEES and other sources found through lookup.
