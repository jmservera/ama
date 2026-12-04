---
title: Issue 2736 live verify2 details
ms.date: 2026-12-03
---

## Phase 1 tests (`test_reference_grounding.py`)

* General skill on a case, stub model returns truncated typed JSON: expect `kind == "answer"` from the rules fallback (`decision-rules-fallback`), not `reference-contract` withheld. Fails before.
* Same, stub model returns text containing a value the user cannot see (isolation withheld): expect the rules answer, and the withheld value absent from the reply.
* No-case thread with truncated JSON: still withheld `reference-contract` (no fallback without a case).

## Phase 2 tests

* `unsupported_claims("No, it is not the complete PAS 2035 standard.", [partial source], partial_reference=True, question=...)` is empty; "the work is complete" still flagged; without partial_reference still flagged.

## Phase 1 and 2 fix

* `ungrounded` set adds reasons `reference-contract` and `isolation-withheld`.
* `PARTIAL_REFERENCE_LIMITATION` gains `(?<=\b(?:the|a) )complete(?= (?:PAS \d+ |[A-Z]+ \d+ )?(?:standard|document|text|specification)\b)`.
