---
title: Issue 2896 staff chat reply wording
description: Grounding eval judge defects in withheld, abstain and reference replies and the template fix
ms.date: 2026-12-05
---

Refs #2896. Retrieved 2026-12-05. The issue body could not be read, so the owner brief goal is the criteria list.

## Fix

* Every withheld notice now says it was withheld by a safety check and names no cause; each gives a case card check or the data owner as a person. `ABSTAIN` and `NOTHING_RETRIEVED` give the same route.
* `UNGROUNDED` stays textually distinct because `chat_panel._ask` compares reply text to it; only wording changed, no gate.
* Reference instructions ask for typed `reference/<id>` citations, proposed wording for future provisions and a statement of listed gaps. Answers on the legacy path append the listed gaps and cite `reference/status`.
* The core AI eval expectation now looks for the generic phrase. Captured live reports under `src/agents/evals/` are historical and unchanged.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Withheld replies give a generic reason, no specific cause | Proven (unit) | `test_withheld_notices_claim_no_specific_cause` |
| C2 Withheld replies point to a manual or human route | Proven (unit) | `test_withheld_and_abstain_notices_give_a_human_route` |
| C3 Abstain replies give a human route | Proven (unit) | same test, `ABSTAIN` |
| C4 Proposed or future excerpts worded as proposed | Proven for the model instruction only | `test_reference_instructions_require_typed_ids_proposed_wording_and_gaps`; model compliance is not proven without a live model run |
| C5 Typed `reference/` IDs always published | Proven (unit) for the legacy path (`reference/status` appended) and instruction | `test_legacy_reply_discloses_reference_gaps_and_the_status_citation` |
| C6 Retrieval gaps disclosed | Proven (unit) | same test; typed path already shows gaps (`test_supplied_metadata_is_guarded_before_publication`) |
| C7 No auth or isolation gate behaviour change | Proven by diff review and 1324 related tests passing apart from 2 telemetry errors caused by a missing opentelemetry package, unrelated | gate code untouched; `UNGROUNDED` kept textually distinct because `_ask` compares it by value |
| Live demo proof | Unproven | not deployed; the issue body was unreadable (REST 404, GraphQL rate limited), so the owner brief goal was used as the criteria list |
