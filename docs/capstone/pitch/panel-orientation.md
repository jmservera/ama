---
title: Panel orientation for the Zava Forward pitch
description: One-page guide to the argument, the pitch pages, the depth behind them and what is and is not proven
ms.date: 2026-12-03
ms.topic: overview
---

## What this is

Zava Forward is a shared case workflow with five bounded AI assistants, built
for a fictional housing association (Case Study 48, Zava North Homes). I am
asking the panel to sponsor a pilot that compares the same workflow with and
without AI. The deck is in speaking order: pages 1 to 29 are the pitch, pages
30 to 32 are additional content. Page 33 holds the screen for questions,
page 34 is the question index and pages 35 to 68 are the appendix.

The pitch is planned for 18:30 inside a 40-minute interview, which
leaves time for your questions at any point. You do not need to read the
appendix first. It is there so that a question has a page to land on.

## The story in one paragraph

Zava has 60,000 homes and a retrofit programme that is behind plan. Awaab's Law
widened on 30 November 2026 to hazards such as excess cold, so the same teams
now carry a legal clock as well as a delivery target. Homes stall when evidence
and responsibility pass between teams, and a dashboard that counts starts hides
that. So I count accepted homes per week and ask a narrower question than "can
AI do this?": does bounded AI, added to a shared workflow, produce more
accepted homes than the same workflow without it? Rules handle predictable
checks, a decision model and a language model prepare evidence and drafts, and
people decide. The recommendation is a 16-week pilot with a reversal test: if
rules match AI after review effort, we keep the simpler route.

## The argument in five blocks

| Block | Time | Pages | The claim it makes |
| --- | --- | --- | --- |
| Context, problem, stakeholders and stakes | 2:55 | 1 to 6 | The legal and financial pressure is real, delivery stalls at handoffs, and five kinds of people use the product |
| Options, architecture, trade-offs, evidence and recommendation | 10:35 | 7 to 24, skipping 9 by default | Bounded AI is worth testing only if it beats the workflow and rules |
| Demo | 2:00 | 25 and the executive cut | One blocked home becomes one owned next action |
| Risks, limitations, cost and the close | 3:00 | 26 to 29 | What the pilot must prove, what it costs and the decision requested |
| Questions and discussion | 21:00 | 33, with 34 onwards as needed | Your questions, with a page ready for most of them |

Inside the second block the order is: the three options (7); how the work got
here (8 to 10); the architecture, the worked law example and the controls (11
to 21); how answers are measured and what the published study found (22 and
23); and the pilot proposal (24). The delivery history is on page 68.

## Where to go for more depth

The pitch pages carry the executive reading. Each topic below has a page that
goes further, for a question that wants the mechanism, the alternative or the
limit.

| Topic | Pitch page | Further depth |
| --- | --- | --- |
| Alternatives and why not buy or replace | 7 | 35 (bounded AI against workflow and rules), 36 (integrate or replace the housing system), 54 (Fabric against SQL) |
| Architecture and trade-offs | 12, 14 | 44 (full application architecture), 38 (where rules, the decision model and generation fit), 37 (autonomy levels met or changed) |
| Security and data | 18 to 21 | 55 (hallucination and prompt injection), 56 (UK data boundary), 41 (what stops rubber-stamping) |
| Failure and resilience | 18 to 20 | 50 (model, cloud or deployment failure), 63 (what each service does when it fails) |
| Cost | 27, 28 | 39 (technology cost today), 59 to 61 (the Tokenomics unit and limits on runaway use), 62 (grant evidence value against the cost of assistance) |
| Business case | 10, 24 | 42 (will it double delivery and capture GBP 40 million), 43 (per-home business case and cash exposure) |
| Evaluation and study | 22, 23 | 45 (what proves it is real), 65 (each evaluation run), 66 (how the demo model was chosen), 67 (model price and data residency), 47 (the coding study) |
| The decision | 24, 29 | 49 (what must happen before a pilot or production decision), 51 (when we can go live and who owns the next step) |

## What is built, and what is not

On page 15 each step of one question carries a chip. Entra sign-in, the role
and case checks, the choice of specialist and the check before an answer is
shown are implemented. The law store (1,313 provisions from 16 sources), the
model draft, the saved-document view and the Foundry traces are configured,
which means set up in the environment but not yet accepted end to end. The
deployed models are GPT-4.1 nano for staff, GPT-4.1 mini for residents and
Microsoft Decision 1.1 for the document gap check.

The data is synthetic and no real resident data has been used. These things are
not measured yet, and the pilot exists to measure them: the gain in accepted
homes per week, total effort including review, production capacity, the all-in
cost, and whether residents understand the service. Resident views so far come
from desk research and role exercises, not interviews. UK-only processing is a
proposed boundary, not an attested one.

On the evaluation, 30 synthetic reference questions are scored by a separate
judge model, and the 30 are AI-generated and not expert-reviewed. On the six
baseline questions, between zero and three passed all seven checks, depending
on the run. The separate tuning history lists up to 21 of 30 on one tuned
corpus; Foundry shows those runs as completed. I don't use that number as a verified result
or as evidence for raising an assistant's autonomy.

## Where to look

| What | Where |
| --- | --- |
| The deck | [PDF](../deck/zava-forward.pdf) and [PowerPoint](../deck/zava-forward.pptx), same page order |
| What I will say, page by page, with timings | [Speaker script](./speaker-script.md) |
| Answers to the likely questions, with evidence | [Question bank](./questions-and-answers.md) |
| How the demo runs and what to do if it breaks | [Demo runbook](../demo/runbook.md) |
| What changed in this version, the evidence checks and the open decisions | [3 December review](../source/review-2026-12-03.md) |
| The published study | [Everything but the Software, arXiv:2611.38898v1](https://arxiv.org/abs/2611.38898v1), also on [alphaXiv](https://www.alphaxiv.org/abs/2611.38898) and in a [LinkedIn post](https://www.linkedin.com/posts/jmservera_githubcopilot-hvecore-aiagents-share-7534417682377367553-sFMK/) |
| How to rebuild the deck and check it | [Source guide](../source/README.md) |

## How I would like to use the time

Please interrupt. If a question is about something I cover later, I will say
so and either answer briefly or get there first. If I do not know something or
have not tested it, I will say that and name what I have validated. If a
question could mean two things, I may ask which you mean, because the right
answer for transaction volume differs from the right answer for a second
locality.
