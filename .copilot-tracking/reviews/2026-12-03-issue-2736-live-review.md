---
title: Issue 2736 live review
ms.date: 2026-12-03
---

Review execution: executed once, against the local diff (2 files) and the changes record. Outcome: conformant for the proven items; the unproven items are routed, not open defects of this change.

## Checks

* Freshness re-query now matches the pre-call query; the bundle comparison still detects real scope changes (existing tests pass).
* The `complete` exemption is limited to `details`; "is complete" and "completed" remain status claims (test and existing partial-reference test).
* Question-named standard digits only support the number token; figures not in sources or the question still withhold (test).
* Grounding, read buttons and telemetry paths untouched; 142 core and 576 api targeted tests pass.

## Routed follow-ups

1. Capture the withheld reason and a hashed trace on live case chat so `isolation-withheld` and `reference-contract` can be diagnosed (evidence: unproven causes in ZF-2025-0122).
2. Deploy and re-run SG-003 live (needs owner-authorised deploy).
3. Deterministic capability answer for an abstained "what can you do" question.
