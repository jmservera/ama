# Issue 2896 research (2026-12-05)

Planning Readiness: Ready. Disposition: executed.

## Source of criteria

The issue body could not be read (REST 404, GraphQL rate limited at 2026-12-05T22:3x UTC). The owner brief goal is used as the criteria set:

* C1 Withheld replies (chat_panel.py, chat_isolation.py) give a generic reason with no specific-cause claim.
* C2 Withheld replies always point to a manual or human route.
* C3 Abstain replies give a human route.
* C4 Proposed or future reference excerpts are worded as proposed, not current.
* C5 Typed `reference/` citation IDs are always published.
* C6 Retrieval gaps are disclosed.
* C7 No behaviour change to auth or isolation gates.

## Findings

* `chat_isolation.REFUSAL` names a cause ("asked for an action or exposed content") and a route without a person.
* `chat_panel.py`: WITHHELD, ISOLATION_WITHHELD, ACTION_WITHHELD, UNGROUNDED, REFERENCE_CONTRACT_WITHHELD claim specific causes; NOTHING_RETRIEVED and ABSTAIN route to "the data owner" only; REFERENCE_CONTRACT_WITHHELD has no manual route.
* `reference_grounding.INSTRUCTIONS` does not require proposed wording, typed `reference/<id>` citation or disclosure of listed gaps; `visible_notice` shows no IDs; gaps appear only in the model prompt (`Missing reference evidence`).
* Gate logic (`withhold_reason`, isolation checks) is separate from the text constants, so wording changes leave gates untouched.

## Live demo proof

The eval defects are wording defects in code templates; the Azure demo is not changed by this branch (no deployment), so live replies cannot show the fix. Live proof is unprovable for the demo until deployment; criteria are proven by unit tests instead.
