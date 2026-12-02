---
title: Review, issue 2697 rules-fallback grounding
date: 2026-12-02
---

Executed once over the diff of `chat_panel.py`, `chat.js` and the tests. Outcome: no blocking findings; open items routed to follow-ups.

* The grounding step runs only for a final `answer` from `workflow-only` with a case, so withheld, refused, consent and gap-check replies are unchanged.
* Case citations stay first; reference keys are appended and the reference notice added once.
* Receipt fields derive from the final citations, so a financial hold that clears citations also clears grounding fields.
* Residual: the reference provider is called without error handling, as on the model path; a law-store failure would fail the turn.
* Residual: no browser proof and no live proof (C6).

Follow-ups: 1 deploy and prove the popup live from a rules answer; 2 browser proof of the footer.
