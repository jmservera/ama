# Review: issue 2736 notice wording (2026-12-05)

Executed once on the diff after implement-done. Outcome: conformant, with open items routed to later work.

* The override is last in `ChatPanel.ask`, so receipt, diagnostics and the withhold log keep the true reason; only the user text changes.
* Case chats and omitted-reference turns keep existing notices (no regression in 135 chat tests).
* The instruction sentence is prompt text only; its effect on model replies is unproven.

Routed follow-up: re-run the round 7 judge (live model spend, owner harness) to measure the score change against 12/30.
