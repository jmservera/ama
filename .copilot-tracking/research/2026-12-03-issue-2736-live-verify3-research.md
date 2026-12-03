---
title: Issue 2736 live verification 3 research
ms.date: 2026-12-03
---

Goal: verify demo revision 0000315 (main acb7e41fa, 100% traffic, healthy) live as the test user.

Research disposition: executed. Planning Readiness: Ready.

## Findings

* Live case chat on ZF-2025-0122 (Playwright): the general and safety questions are still withheld on 0000315; the multi-agent question is answered by the Funding evidence agent with 8 sources.
* API matrix (general skill): 0122 is `reference-contract` (600 completion tokens, context 15926 of 16000) and `isolation-withheld` for the safety question; 0148 is `isolation-withheld` for both; 0331 answers both.
* Code cause: the #2748 fallback fires only for `abstain`, unsupported claims, the output guard and a capped `reference-contract`; `isolation-withheld` never falls back, and a capability question has no cited rules answer.
* `isolation-withheld` gate: `ChatIsolation._withheld` on the parsed reply and each cited source; it matches values present in the raw case but absent from the role projection (3+ characters on high-sensitivity paths, 5+ elsewhere) plus other cases' sensitive values. Cases 0122 and 0148 carry safety flags; 0331 does not. The matched value is not retained and the private data is not read, so the exact value is unproven.
* Read saved document proven on a case answer (three regulatory sources, one opened the saved MEES copy).
* App Insights since 03:04Z: invoke_agent spans ok; failures are my invalid-skill 400s (3 invoke_agent, 1 chat) and 2 db.transaction write-lock failures near sign-in; AppExceptions 0.
* Staff grounding with case context: 0 of 6 against the 2 of 6 baseline (SG-003 now answers).
* Throwaway evaluator version and eval deleted.
