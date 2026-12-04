# Review 2026-12-04: issue 2737 live (single pass)

Execution: executed once after implementation. Outcome: conformant for the changed boundary (chat_panel.py three lines, one test, evidence note). Findings routed to follow-ups, no second review.

* Diff checked: only the `ungrounded` path widened; isolation, action-claim, regulatory guard, unsupported-claim gates unchanged; names note preserved; existing empty-answer test still withholds when no rules are citable.
* Open: fix is not deployed (unit-proven only); `input-limit` on long threads limits model-backed history; raw sub-agent text is not logged; 429/ledger holds need owner decisions.
* Human review and hosted CI remain required; full tier gate belongs to the coordinator.
