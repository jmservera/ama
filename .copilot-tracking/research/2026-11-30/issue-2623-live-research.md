---
title: Research for #2623, Decision 1.1 gap_check in the capstone Tokenomics story
ms.date: 2026-11-30
---

## Disposition

Research disposition: executed. Planning Readiness: Ready.

## Scope

Documentation-only change. Issue #2623 has no tick boxes; its acceptance criteria are the
sentences of the goal. Tier: focused (no `src/` change). PR #2622 (issue #2618) is open and
unmerged, so only its research note is brought onto this branch; no `src/` file is copied.

## Findings

* Route: `presentation_route.steps` in `docs/capstone/source/slides.json` sums to 670 s, plus the
  110 s demo is 780 s (13:00); slot 900 s, reserve 120 s. Order B28, B27, S18 is asserted by
  `tools/test_capstone_pitch_docs.py`.
* B27 (page 55, native, on the route) is the Tokenomics allocation slide. Its DOCUMENT JUDGING card
  and its spoken text already say "known gap checks use no model tokens; interpretation may need a
  bounded judge". Decision 1.1 `gap_check` fits that sentence: rules first, a small typed decision
  model for document questions rules cannot read, the chat model only for narrative.
* B25 (page 53) and B26 (page 54, cache and cheapest model) are appendix answers; B26 has
  `revised_notes` (list) and B25 uses `notes`.
* Evidence from PR #2622 research note (`docs/reference/research/issue-2618-gap-check-2026-11-30.md`):
  deployment `decision` of `Microsoft-Decision-1.1` Succeeded; one live probe returned a `noul`
  answer in HTTP 200 with usage 35 input plus 1 output tokens; one call through `Ai.decision()`
  returned 44 tokens; design is one question per evidence kind (EPC, Survey, Design, Consent), so
  four requests per readable document; a rapid second call returned 429, so the task abstains to
  a person. Registered disabled by default with a constructed-fixture release record (200 calls,
  200000 tokens). Thresholds 0.8 and 0.2 are proposals.
* Unmeasured, stay Unknown: price of the decision model, cost per accepted outcome, accuracy
  against held-out documents, any saving against the chat model, live deployed-app behaviour.
* Measured chat-model figure already in the deck: 2,522 tokens for the synthetic batch (B28),
  no accepted-outcome denominator. It is not comparable with 36 or 44 tokens (different task,
  documents and prompts); no ratio is drawn.

## Per-criterion plan

| Criterion | Proof route |
| --- | --- |
| Feature on main route as Tokenomics theme | B27 spoken step, card text, notes; manifest test |
| Typed decision model versus chat model, no prose | Wording sourced to PR #2622 note |
| Measured or evidence-based tokens only | Only 35+1 and 44 tokens quoted, cost Unknown |
| slides.json, B25/B26, tokenomics pages, script, Q&A | Edit manifest, regenerate script/Q&A |
| 13:00 budget kept | Route arithmetic in test |
| No PPTX hand edit; Invoke-Capstone; test | Try Build, then run test |
| Agents hosting and tracing untouched | Diff scope check |
