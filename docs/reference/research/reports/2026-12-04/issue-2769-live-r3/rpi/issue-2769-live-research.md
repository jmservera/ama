# Issue 2769 live research (r3)

Disposition: executed. Planning Readiness: Ready.

* The issue has no ticked checklist; criteria inferred from its body: C1 designer agent and taste skill review, C2 less text, C3 WCAG/plain language/Fluent 2, C4 live test with demo user, C5 no breakage of chat, telemetry, isolation.
* Prior commit 746b581a43 folded record details on Overview, Blockers, History. Live words (ZF-2025-0031, 1440x900): Resident 907, Quality 615, AI 682 unchanged.
* Live structure probe of the Resident tab: "Challenge a suggestion" section is 466 of 907 words; its history list renders one visible summary per suggestion ("Suggestion <id>: No recorded correction"), 28+ rows on this case, each opened by default as a visible line.
* Real defect candidate: `historyFor` in `src/api/src/zava_forward/api/web/panels.js` shows all suggestion summaries inline. Fix: keep the status and Newer/Older buttons visible and fold the list in one closed details.
* Affected check: `src/api/checks/challenge_browser_check.py` clicks the inner summary; it must open the outer disclosure first.
* Quality (343 words of checks) and AI (605 words, technical suggestion details already folded) are data-driven and left as unproven/open.
