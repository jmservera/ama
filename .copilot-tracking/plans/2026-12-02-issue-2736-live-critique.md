# Critique: issue 2736 plan (single pass, 2026-12-02)

Verdict: Proceed with changes.

* C1 Rules-first for "safety" skips the model, so a safety question never gets generative text. Accepted: grounded, cited rule text is safer for compliance questions and fully deterministic.
* C2 Wording must not claim a rule is "met" or "non-compliant" (legal determination). Applied: reply states a named person decides and only restates records and the sequence.
* C3 Widening blocked with "wrong|issues" could change existing routing. Applied: placed after funding, claim and unblock; regression run of chat tests required.
* C4 Loosening the unsupported-claim or guard checks. Rejected: weakens gates; not the cause.
* C5 Specialist skills must not gain unrelated facts. Applied: only the `hazards` root is added for this intent, as for unblock.
