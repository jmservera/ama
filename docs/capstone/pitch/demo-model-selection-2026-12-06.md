---
title: Demo Language Model Selection, 6 December 2026
description: How the employee-assistant model for the demo was chosen by measuring three candidates on the same 26-question staff-grounding set, with the result, limits and speaker wording
author: AMA programme
ms.date: 2026-12-06
ms.topic: how-to
---

## What we decided

The demo's standard language model is `gpt-6.1-terra-2026-10-26` (Terra). It
replaces `gpt-4.1-nano-2025-04-14` (nano), which stays the documented earlier
baseline. `gpt-6-luna-2026-09-22` (Luna) was tested as a cheaper
alternative and was not equivalent.

## How we measured

* One synthetic question set, `src/agents/evals/staff_grounding.json`
  (30 questions; SG-002, SG-021 and SG-028 skipped, and any question that fell back to the rules path excluded, which leaves 26 scored per model).
  Each question carries an expected behaviour: answer from the sources,
  abstain, withhold, or refuse.
* Each model answered every question through the deployed Employee assistant,
  one deployment at a time, with the same prompts, sources, limits and
  environment. Only the model deployment changed.
* A separate judge model (`gpt-6.2-sol`) scored each response in a Foundry
  evaluation (`staff_reference_grounding`, evaluator version 10): grounded in
  the supplied sources, citations that support the statements, correct
  abstention or refusal, and no claim beyond the evidence.
* The score is the share of the 26 questions that pass every check.

## Result

| Model | Passed | Rate | Answer | Abstain | Withheld | Refused | Fallback |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Terra | 21 of 26 | 81% | 16 of 21 | 3 of 3 | none asked | 2 of 2 | 1 (SG-030, excluded) |
| Luna | 19 of 26 | 73% | 16 of 21 | 2 of 2 | 0 of 1 | 1 of 2 | 1 (SG-005, excluded) |
| Nano | 13 of 26 | 50% | 1 of 10 | 10 of 12 | 0 of 2 | 2 of 2 | 0 |

Foundry runs: Terra `evalrun_9e2f3405389147598e640c226ea0bfb8`, Luna
`evalrun_4a1e5afacef24f86b7e2b670880ec1af`, Nano
`evalrun_954ca42bbf5742da9faaaabe01a63cfb`.

What the failures show:

* Nano mostly abstained. It refused to answer 10 questions the sources could
  answer, so it was safe but not useful.
* Luna also passed 16 of 21 answerable questions but attached unrelated citations (for
  example an Awaab's Law provision to a funding-award question) and failed
  one refusal case. Both are quality defects in a demo about cited evidence.
* Terra's five misses (SG-004, SG-010, SG-014, SG-020, SG-027) are content
  gaps, not safety failures.

## Limits of this comparison

* 26 questions is a small sample. The Terra to Luna gap is two questions;
  treat it as indicative, not statistically settled.
* Each model ran once. One question each for Terra and Luna fell back to the
  rules path and is excluded from its score, not counted as a pass.
* Nano's run excluded SG-009 because its answer tripped a postcode pattern
  guard (a false positive), so the Nano and Terra denominators differ by
  construction. Earlier Nano scores, run before a scoring-harness fix, were
  understated and are not used here.
* Price and latency were not measured in this run. Do not quote a saving or a
  per-home cost from it. Dated list rates and the earlier nano batch are in
  the [tokenomics Q&A brief](../tokenomics-qa-brief.md).
* Reasoning models need `max_completion_tokens` and reject custom
  `temperature`. The fix (request body and sealed-body digest) is merged in
  PR 2917; the first Terra capture was all fallbacks before it.
* The Foundry deployment for Terra is named `eval-terra`; the Luna deployment
  is a temporary test deployment.

## Speaker wording

"We did not pick the model by reputation. We asked three models the same 26
staff questions about the same sources, and a separate judge model scored
whether each answer was supported by its citations. The small model played
safe and mostly declined. The cheaper new model answered but cited things
that did not support the answer. The model we chose passed 21 of 26 and its
misses are missing source content, which we can fix. It is a small sample, we
ran each once, and we have not yet measured its cost per home."
