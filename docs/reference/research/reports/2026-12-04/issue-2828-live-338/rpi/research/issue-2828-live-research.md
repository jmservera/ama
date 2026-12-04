# Research: issue 2828, live baseline on revision 338 (2026-12-04)

Disposition: executed. Planning Readiness: Ready. Refs #2828.

## Findings

* Revision 338 (commit 74134f8d8) returns origin decision_rule for all six Awaab's Law asks. Since 9e8889bef7, `chat_panel.ChatPanel.ask` replaces a checked model draft that omits a timescale the stored provisions state (`missing_law_timescales`) with the stored-provision answer (`law_rules_answer`, source `reference-rules`, origin decision_rule). The replacement is the designed behaviour; the draft is the cause.
* Live App Insights (workspace log-cutover-test, conversation CT-8e9571ab591f4da3 and CT-3949e2beaabf440d): one `chat` call, 212 output tokens, and on the agent span `zf.failure.reason unsupported-status` (a status word such as "confirmed" or "completed" failed the source check) in at least some runs. Draft text is not retained in telemetry.
* Reproduction with the exact production prompt (captured from `ChatPanel` with the real law store) against the live deployment `standard` (gpt-4.1-nano-2025-04-14): with the revision 338 system-prompt hint ("The excerpts state 24 hours, 10 working days, 5 working days; the answer must mention each of them") the model states 10 and 5 working days and omits 24 hours in 6 of 6 direct calls. The hint in the system prompt is ignored by this model.
* Experiments (direct calls, temperature 0.2): the same request placed at the end of the user turn gave all three timescales, supported, in 3 of 3 (user turn only) and 3 of 3 (user turn plus the existing system hint); a system-prompt-only rewording gave 0 of 3.
* Full `ChatPanel` pipeline locally with the live model (case page 3, home page 3): before the change 0 of 3 generative (decision_rule, one run also showed the unsupported-status withhold); after moving the request into the user turn 6 of 6 generative_model, 1 model call, three timescales stated, source check unchanged.
* The source check (`unsupported_claims`, `STATUS_CLAIM`) is untouched and stays so.

## Meter alert rows (46 in 3 hours)

* The check counts ledger `alert` rows. Reasons are not exposed by `/api/ai/meter`, so the cause is read from App Insights (10:58 to 13:58 UTC, `zf.failure.reason` on agent spans):
  * 33 `spend-held` chats (employee-assistant 20, general 13), 11:51 to 11:59, a burst after a 11:47 to 11:51 provider disturbance (provider-unavailable 4, model-unavailable 4, timeouts, gap-check rate-limited): the 15-minute call window was exhausted, so each chat raised an alert row.
  * 13 `financial-held` background assistant tasks (assessment-preparation 7, funding-evidence 6) at 11:50, 12:40 and 13:32 to 13:37, directly after timeouts and revision restarts: an unmatched reservation older than 40 s is held as liability-unknown (`ai_consumption`), which raises an alert row per later attempt.
  * 33 + 13 = 46, matching the check.
* Not a regression from #2840 and not a code defect found in this loop; it is rehearsal and restart burst load. The 3-hour window clears on its own. Not changed: raising limits or the meter belongs to the owner (preparation only).

## Process note

A prototype of the fix was written during research to test the hypothesis and was then reverted; the fix is re-applied from the plan after the plan-done boundary, so source edits follow implement-start.
