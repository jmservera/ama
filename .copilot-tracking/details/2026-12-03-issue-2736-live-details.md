---
title: Issue 2736 live phase details
ms.date: 2026-12-03
---

## Phase 1 tests

* `test_chat_panel.py` or `test_reference_grounding.py`: a general question with no reference match ("Hello") on a case thread and on a no-case thread, stub model returns a valid typed reply citing `workflow/boundaries`; expect `kind == "answer"`. Fails before the fix with `scope-changed`.
* Same with a model-unavailable stub: expect the ordinary fallback, not the withheld text.
* Unit tests of `unsupported_claims`: an identifier named in the question ("PAS 2035") is supported; the same number not in the question stays unsupported; "complete details" is not a status claim; "the work is complete" stays unsupported.
* End-to-end SG-003-shaped reply (cites `reference/status`, says "PAS 2035" and "complete details") answered.

## Phase 2 fix

In `_ask`, remember the query used for the effective reference bundle (the question, or empty when the fallback was used) and use it for the post-call freshness query.

## Phase 3 fix

`unsupported_claims` accepts an optional `question`. Identifiers of the form letters then digits in the question (regex `\b[A-Z]{2,}[ -]?(\d{3,5})\b`) add their numeric part to the supported tokens. `complete` before `details` is not counted as a status claim. Everything else is unchanged; status words and figures not in sources still withhold.
