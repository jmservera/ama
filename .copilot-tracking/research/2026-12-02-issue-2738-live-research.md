---
title: Issue 2738 live research
ms.date: 2026-12-02
---

# Issue 2738 research

* Task: remove the plain-language checkbox and the programme/legal/compliance/DPO notes block from the Regulatory alerts panel; always show alerts and their explanation without the "In plain words:" prefix; add a short AI-generated notice. Synthetic demo, desktop only.
* Research disposition: executed. Planning Readiness: Ready.
* The issue body lists no acceptance criteria ("research, reproduce, fix, test; do not break existing behaviour or telemetry"). The owner goal in the worker brief is used as the criteria set (AC1-AC7 in the changes record).

## Findings

1. The panel is `regulatoryAlertsPanel` in `src/api/src/zava_forward/api/web/chat.js`. It appends `regulatoryPlainMode(root, "alerts-plain-mode")` (checkbox, live state text, help text) and `regulatoryGuidance(me.user.role)` (role help, "For everyone handling data ... ask the DPO owner if unsure", "Juan Manuel Servera is the exercise Legal, Compliance and DPO owner").
2. The explanation lines (`.plain-explanation`) are hidden by `.regulatory .plain-explanation{display:none}` and only shown when the root has `plain-language`, which the checkbox toggles. `regulatoryPlainMode` also adds `regulatory plain-language` to the root.
3. The "In plain words:" prefix appears in four coverage explanations in the alerts panel and in the no-source list item of `regulatorySources`, which the cited-lookup chat panel also uses.
4. `regulatoryPlainMode` and `regulatoryGuidance` are also used by the cited regulatory lookup panel (`regulatoryChatPanel`), which sends `plain_language` to its endpoint. Scope is the alerts panel only, so these helpers stay for the lookup panel.
5. Alert explanations are static templates in the browser (`meanings`, coverage text). The panel also says "No AI model is used for any role" about the checks. Adding an "AI generated" notice follows the owner instruction; the wording conflict with the per-alert model-usage line is recorded as a follow-up for the owner, not changed here.
6. Telemetry (`src/core` `chat_panel.py`, `assistants.py`, `telemetry.py`) holds no alerts-panel copy; no source change is needed there. Its tests are run as a regression guard.
7. Live baseline reproduced on `ca-cutover-test-demo-api` (revision `0000312`, image `zava-forward-api:64b022a7f`) with a Playwright staff sign-in (credentials read at runtime, not printed): checkbox present, toggle label, DPO note present, one "In plain words:" line, no AI notice. See [live-before.json](../../docs/reference/research/issue-2738-alerts-ai-notice-2026-12-02/evidence/live-before.json).
8. Existing tests that encode the old behaviour: `test_accessibility_baseline`, `test_alert_chat_input_label_pii_notice_a11y`, `test_alert_chat_plain_language_noncolour_215`, `test_alert_chat_role_wcag_plain_matrix`, `test_epic215_doubt_route_held_state_wcag_parity`, `test_regulatory_a11y_cues`, and the browser harness `src/api/checks/regulatory_ux_check.py`.
9. Process note: a draft of the `chat.js` edit was made before the implement-start witness and immediately reverted (`git checkout`); the final edit is made after the witness. The draft was never committed.

## Gaps and limits

* Live after-state cannot be shown: deploying an image is an Azure change not authorised by this goal and the task is local-only (no push). The live after-proof is stated unproven; a local Playwright proof is used.
* DPO/Legal approval and person-run assistive-technology testing are out of scope for the demo (owner decision 2026-11-18).
