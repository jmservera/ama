<!-- markdownlint-disable-file -->
# Task Research: Capstone deck model wording, evals explanation and persona visuals

| Field              | Value                                                                        |
|--------------------|------------------------------------------------------------------------------|
| Date               | 2026-12-03                                                                   |
| Researcher / agent | rpi-research (AMA Presentation Communications Strategist session)            |
| Output mode        | convergence                                                                  |

## Executive Summary

* Bottom line: The deployed account `aif-cutover-test-rzsrg` (uksouth) serves the product from three model deployments, and the deck names the wrong ones. Staff chat and briefings run `standard` = GPT-4.1 nano; the resident assistant uses `resident-mini` = GPT-4.1 mini; the document gap check uses `decision` = Microsoft Decision 1.1. `gpt-6.2-sol` is deployed but no application binds it; it is the judge model in every hosted evaluation run on file. Pages 20 to 22 print "gpt-4.1-mini · gpt-4.1", which matches no deployment.
* Why this matters: A CTO or CISO reading the PDF can check the model list in minutes. The evals also answer the CxO question "how do you know the agents are right?", and the honest answer supports the deck's "autonomy is earned" argument: on real model outputs the judge passed 1 to 3 of 6 baseline questions.
* Research status: Complete. One item needs an owner call (see Decisions).
* Confidence and uncertainty: High on deployments and app bindings (read live from Azure today). High on eval counts (read from committed result files). Medium on the resident assistant's runtime binding, because the resident app exposes no model variable and the binding rests on the runbook and the `resident-mini` deployment.

## What You May Not Know

* Two different eval scores exist and a CxO will confuse them. 21 of 30 is the seventh tuning run on one 30-case corpus (rubric fit, not independent quality). The later runs use answers on the six baseline questions and score 3, 2 and 1 of 6; the last of them used actual outputs from the nano model. The deck must show both and say which is which.
* The judge model is a different, stronger model than the one under test. That separation is the point of the explanation: the nano model never grades itself.
* `gpt-5.4-mini` is also deployed (GlobalStandard, capacity 1000) and no repository file, eval result or app variable uses it. Do not name it on a slide until the owner says what it is for.
* The photo of Aadi Kapoor is the Microsoft demo tenant's sample profile photo for a fictional user: a 240 by 240 JPEG. His sign-in address contains the tenant domain, so only the photo, never the address, should reach the deck.
* The spoken route has 50 s of buffer. Any added spoken slide must be paid for by trimming, or it eats the 2:00 Q&A reserve.

## Findings

### Deployed models

The account has five deployments. Only three serve the product.

| Deployment | Model | Role in the product |
|------------|-------|---------------------|
| `standard` | gpt-4.1-nano 2025-04-14 | Staff chat, specialist agents, briefings (`AI_DEPLOYMENT` and `AI_DEPLOYMENT_STRONG` both `standard`) |
| `resident-mini` | gpt-4.1-mini 2025-04-14 | Resident assistant |
| `decision` | Microsoft-Decision-1.1 | Document gap check (capacity 1) |
| `gpt-6.2-sol` | gpt-6.2-sol 2026-11-17 | Evaluation judge only |
| `gpt-5.4-mini` | gpt-5.4-mini 2026-03-17 | No use found |

* Questions: Q1, Q2
* Evidence state: evidence-backed finding
* Evidence: C1, C2, C3, C4, C5, C6
* Confidence and limits: High for staff and decision paths. The resident binding rests on C3 and the deployment name; the resident container app lists no model variable.

### The deck disagrees with the deployment

Pages 20, 21 and 22 show "gpt-4.1-mini · gpt-4.1". Page 30 step 5 names no model. The runbook already says the employee aliases bind GPT-4.1 nano and the resident assistant binds GPT-4.1 mini. The existing caveat that configuration does not prove the model used in a given turn stays.

* Questions: Q1
* Evidence state: evidence-backed finding
* Evidence: C7, C3, C4
* Confidence and limits: High.

### How the evals work

A fixed set of 30 synthetic question and answer pairs (easy 6, grounding 9, hard 6, negative 6, safety 3) is the reference. A boolean rubric on the Foundry evaluator, run by `gpt-6.2-sol`, checks per answer: source entailment, citation fidelity, authority and currency, missing-source abstention, case and reference separation, human and privacy boundaries, instruction isolation. Every dimension must pass; there is no average that hides a failed safeguard. A person reads the failures. The pairs are AI-generated, not expert-reviewed, and three keep SME-review flags.

* Questions: Q2, Q3
* Evidence state: evidence-backed finding
* Evidence: C8, C9
* Confidence and limits: High on method. The evaluator scores rubric fit, not legal correctness, and the guide says so.

### What the evals show today

| Run | Answers judged | Result | Meaning |
|-----|----------------|--------|---------|
| Tuning run 7, one 30-case corpus | Constructed answers | 21 of 30 (70 percent) | Rubric fit after seven tuning passes; not independent quality |
| Answer quality, 1 Dec | Baseline answers | 3 of 6 | Older baseline |
| Typed reassessment, 1 Dec | Baseline answers | 2 of 6 | Current baseline |
| Model pilot, 1 Dec | Actual nano outputs | 1 of 6 | Source entailment failed 3 of 6, abstention failed 4 of 6 |
| Live rerun, 3 Dec | Live demo answers, one sample each | 1 of 6 | Indicative; one false-positive postcode masked before judging |

The result is a fair pitch asset. It shows the team measures answer quality, that the measure currently says "not good enough to raise autonomy", and that this is why the assessment and funding agents stay at level 2 on page 19.

* Questions: Q3
* Evidence state: evidence-backed finding
* Evidence: C6, C10, C11
* Confidence and limits: Six items per run, one sample each, non-deterministic model. Show counts, never a percentage of quality.

### Aadi Kapoor has a usable photo; the other personas have none

The tenant holds Aadi Kapoor with a default photo. No tenant user matches the sponsor, resident, contractor or reviewer personas, and the resident and contractor must not look like real people. Those four need icons.

* Questions: Q4
* Evidence state: evidence-backed finding
* Evidence: C12, C13
* Confidence and limits: High. The photo file stays outside the repository until the plan places it.

### The persona page is dense for a first spoken slide

Page 5 has 25 visible text boxes and about 206 words: five people, four rows, with initials in discs. Each disc is a 0.56 inch text box, so a picture or icon replaces it in place without moving the grid.

* Questions: Q4
* Evidence state: evidence-backed finding
* Evidence: C13, C14
* Confidence and limits: High on counts; the right trim is a design call recorded in the plan.

### "Every home at EPC C by April 2030" is an objective, not a forecast

Pages 7 and 8 title the slide "Forecast: every Zava home at EPC C by April 2030", tag the chart FORECAST and open with "ACT 1 · THE FORECAST". The case study states the aim as Zava's own plan ("planning to bring every property to EPC C by 2030"), and the addendum calls it "the clarified objective ... while the 2030 standard remains a proposal". Nothing in the case study predicts that Zava will reach it. The statistical forecast is the workload: the assumed 26 percent below-C share of 60,000 homes gives about 15,600 homes, which the addendum labels a "derived planning benchmark". The chart line (5,327, 9,893, 14,459, 15,600) and 88 a week are the pace the objective requires over 41 months: a target path and a KPI, not a prediction. The page 7 notes already say "test the constraints before calling it a forecast".

* Questions: Q5
* Evidence state: evidence-backed finding
* Evidence: C16, C17, C18
* Confidence and limits: High on source wording. The standard itself is a consultation proposal, so the slide should also say the standard is proposed, not law.

## Recommendation and Alternatives

* Recommendation or decision state: Align every model mention to the three serving deployments; add one spoken evals slide after page 30 and one appendix evals-results page; trim page 5 and replace initials with Aadi's photo and four icons.
* Rationale: C1 to C6 give the true model list; C6 and C10 give a truthful, visual eval story that backs page 19; C12 to C14 show the persona change is a drop-in replacement.
* What could change this result: The owner naming a use for `gpt-5.4-mini`; a failed fit check on the architecture boxes; the spoken route running over 13:00.

| Option | Benefits | Costs and risks | Evidence | Disposition |
|--------|----------|-----------------|----------|-------------|
| Evals as one spoken slide plus one appendix page | Visual, honest, links to autonomy | About 35 s of spoken time; appendix renumbers again | C6, C10, C15 | Selected |
| Evals only in notes and Q&A | No route change | CxOs never see how correctness is measured | C6 | Rejected: the owner asked for it in the presentation |
| Evals as a ninth step on page 30 | No new page | Evals are offline, not a request step; page 30 is full | C13 | Rejected |
| Name GPT-6.2 as a production model | Impressive | False: it is judge only | C1, C2 | Rejected |

## Scope and Questions

* Goal: Evidence for correct model wording, an honest evals explanation and a persona visual plan.
* Audience and use: The planner and implementer of the capstone deck, and the CxO panel it reaches.
* In scope: Deployed model deployments and app bindings, eval method and results on file, the persona page, the Entra sample photo for Aadi Kapoor.
* Out of scope: Changing any deployment, role, network or spending limit; running new evals; rehearsal.
* Decision and evidence criteria: Every model name traces to a live deployment or committed file; every eval figure traces to a result file; no resident or contractor looks like a real person.
* Requested output: Convergence on what to change.

| ID | Question | Source | Status |
|----|----------|--------|--------|
| Q1 | Which models are deployed, which serve the app, and what does the deck say? | explicit | answered |
| Q2 | Where is GPT-6.2 used? | explicit | answered: judge only |
| Q3 | What are evals here and what do they show? | explicit | answered |
| Q4 | Can Aadi Kapoor's photo be extracted, and what do the other personas need? | explicit | answered |
| Q5 | Is "every home at EPC C by April 2030" a forecast or an objective, and what is the forecast? | explicit (added 2026-12-03) | answered: objective; the 15,600-home workload is the forecast |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Rationale or input needed | Evidence | Impact of answer |
|-------|---------------------------|--------|-------|---------------------------|----------|------------------|
| D1 | Model wording follows live deployments | confirmed | user | "align model wording to the actual models we are using" | C1, C2 | Edits to pages 20 to 22, 30, runbook |
| D2 | GPT-6.2 is evals only; explain evals in the deck | confirmed | user | Owner statement | C6 | New spoken and appendix pages |
| D3 | Aadi photo from Entra, icons for the rest, trim persona text | confirmed | user | Owner answer | C12, C13 | Page 5 redesign |
| D4 | Name `gpt-5.4-mini` | deferred | agent | No use found; leave it off the slides | C1 | Open item for the owner |
| D6 | Relabel the objective and the pace: "Objective" for every home at EPC C, "Forecast" only for the 15,600-home workload, "Target path" and KPI for the cumulative line and 88 a week | confirmed | user | Owner: "if it's not a forecast but what they are aiming for, change it for something like objective or kpi, but not forecast" | C16, C17, C18 | Pages 7 and 8, notes, index, docs |
| D5 | Pay for 35 s of evals time by trimming 20 s from page 5's script and 15 s from the buffer | proposed | agent | Keeps the spoken route at 12:45 with the 2:00 reserve | C15 | Plan timing |

## Risks and Open Questions

| Priority | Type | Risk, question, or research item | Impact | Smallest action or evidence needed | Owner |
|----------|------|----------------------------------|--------|------------------------------------|-------|
| H | risk | Route has only 15 s of buffer after the evals slide | Q&A reserve at risk | Rehearse once; trim a later beat if over | user |
| M | risk | Eval counts are small and non-deterministic | Overclaiming | Show counts, label "indicative", never a percentage of quality | plan |
| M | open question | Purpose of `gpt-5.4-mini` | Panel may ask | Owner states its use or retires it | user |
| L | risk | Resident runtime binding not read from the app | Wording | Say "resident assistant: GPT-4.1 mini", as the runbook does | plan |

## Planning Readiness and Next Step

| Field | Record |
|-------|--------|
| Research disposition | executed |
| Decision participation | agent-owned (automatic RPI; owner direction already given) |
| Planning Readiness | Ready: C1 to C15 cover all four questions |
| Research depth and helpers | One focused cycle, three waves, no helpers |
| Blockers | none |
| Output mode and planning support | convergence; supports planning |
| Continuation owner | confirmed automatic RPI session |
| Required gates or confirmations | none pending; no deployment or environment change is planned |
| Next action | Plan |
| Primary evidence file | .copilot-tracking/research/2026-12-03/capstone-models-evals-personas-research.md (date: current date) |

## Research Record

### Method and Boundaries

| Field | Record |
|-------|--------|
| Research posture and provenance | focused; bounded to named sources and owner direction |
| Helper lane effort | auto; no helper used |
| Completion basis | All four questions answered from primary evidence; contrarian checks done |
| Explicit limits or deadline | none |
| Codebase and external scope | docs/capstone, src/agents/evals, infra, deployed Azure resources; no web |
| Evidence root | .copilot-tracking/research |
| Constraints and excluded sources | Read-only Azure commands only; CareNova and real names excluded |
| Prior knowledge | RV-001 and RV-002 in .copilot-tracking/reviews/logs/2026-12-03/capstone-product-argument-v3-review.md |

### Extensions and Participation

| Kind | Candidate | Provenance and scoped contract | Selected or skipped reason |
|------|-----------|--------------------------------|----------------------------|
| agent | AMA Presentation Communications Strategist | Selected agent; audience strategy for plan and slides | Selected |
| skill | ama-author-voice, humanizer | Prose for slide copy and script | Selected for plan and implement |
| instruction | AMA repository instructions, web guidance | The deck is a PPTX, not a web change | Documentation rules selected; web skills skipped |

Participation: owner direction (D1 to D3) was given in the review walkthrough; no further question was needed.

### Research Cycle Log

#### Cycle 1

* Active posture, controls, and limits: focused; read-only.

##### Wave 1: Wider

* Evidence: Azure deployments, container app variables, repo search for eval and model names, Entra user list.
* Reflection: Three serving models plus a judge; a photo exists.

##### Wave 2: Deeper

* Evidence: eval result files (judge, counts, dimensions), staff grounding guide, 3 Dec live verification note, runbook table at line 434.
* Reflection: The 21/30 and the 1-to-3-of-6 scores measure different things.

##### Wave 3: Contrarian

* Evidence: Does any app bind `gpt-6.2-sol` or `gpt-5.4-mini`? The API and agents apps show `standard` only; the repository uses 6.2 only as judge; 5.4-mini appears nowhere. Is the photo a real person? It is a sample profile in a demo tenant for a fictional user.
* Reflection: The judge-only claim holds; 5.4-mini stays unnamed.

##### Synthesis and Re-entry

| Material or claim | Evidence | Disposition | Rationale | User-facing effect |
|-------------------|----------|-------------|-----------|--------------------|
| Three serving models | C1, C2, C3 | accepted | Live | Model wording |
| 6.2 is judge only | C2, C6 | accepted | No binding | Evals slide |
| Evals show 1 to 3 of 6 on baseline questions | C6, C10 | accepted | Result files | Honest pitch |
| Name 5.4-mini | C1 | deferred | No use | Open item |

* Another complete three-wave cycle needed: no
* Trigger or stop basis: scope coverage and source redundancy
* Readiness or revalidation effect: none

### Evidence Log

* Helpers: none

| ID | Claim or finding | Source or location | Retrieved and version | Tool | Confidence | Notes |
|----|------------------|--------------------|-----------------------|------|------------|-------|
| C1 | Five deployments in account aif-cutover-test-rzsrg | `az cognitiveservices account deployment list -g ama -n aif-cutover-test-rzsrg` | 2026-12-03 | az cli | high | standard, resident-mini, decision, gpt-6.2-sol, gpt-5.4-mini |
| C2 | API app binds `standard`, version gpt-4.1-nano-2025-04-14; agents app default `standard` | `az containerapp show -n ca-cutover-test-demo-api -g ama` env `AI_DEPLOYMENT`, `AI_MODEL_VERSION`; `ca-cutover-test-demo-agents` env `MODEL_DEPLOYMENT_DEFAULT` | 2026-12-03 | az cli | high | No 6.2 or 5.4 variable |
| C3 | Employee aliases bind nano; resident assistant binds mini; configuration is not proof of per-turn model | docs/capstone/demo/runbook.md lines 85 to 87 | not applicable | read | high | |
| C4 | Default chat model parameter is gpt-4.1-nano | infra/main.bicep `chatModelName` line 142 | not applicable | read | high | |
| C5 | Decision 1.1 deployment named `decision`, capacity 1 | infra/decision-model.bicep `decision` resource | not applicable | read | high | |
| C6 | Judge is gpt-6.2-sol in all four result files | src/agents/evals/staff_grounding_calibration_v3.json; staff_grounding_answer_quality_v1.json; staff_grounding_typed_reassessment_v1.json; staff_grounding_model_pilot_v1.json `judge`, `result_counts` | not applicable | read | high | 3/6, 3/6, 2/6, 1/6 |
| C7 | Deck pages 20 to 22 print "gpt-4.1-mini · gpt-4.1" | docs/capstone/deck/zava-forward-cowork-v2-draft.pptx pages 20 to 22 | not applicable | python-pptx read | high | |
| C8 | Eval guide: 30 pairs, categories, rubric dimensions, all must pass, AI-generated | src/agents/evals/staff-grounding-guide.md `Scope and provenance`, `Checks and metrics` | not applicable | read | high | |
| C9 | 21 of 30 is run 7 of seven on one corpus, rubric fit | docs/capstone/demo/runbook.md line 434 | not applicable | read | high | |
| C10 | Live rerun 1 of 6, SG-003 regression, qualifications | docs/reference/research/issue-2741-live-verify-2026-12-03.md `Staff grounding eval` | not applicable | read | high | |
| C11 | Per-dimension fails in the model pilot | src/agents/evals/staff_grounding_model_pilot_v1.json `dimension_counts` | not applicable | read | high | |
| C12 | Aadi Kapoor exists in the tenant; default photo 232 by 292; 240 by 240 JPEG retrievable | Graph `users/{id}/photo` and `photos/240x240/$value` | 2026-12-03 | az rest | high | File at /tmp/zf-photos/aadi.jpg, 15,277 bytes |
| C13 | Page 5 shapes: 0.56 in disc text boxes; who, asks, gets, ai, decides boxes; about 206 words | docs/capstone/deck/zava-forward-cowork-v2-draft.pptx page 5 | not applicable | python-pptx read | high | |
| C14 | Page 5 is a text layout whose elements are in the manifest | docs/capstone/source/slides.json record S24 | not applicable | read | high | |
| C16 | Original case study states the aim as a plan, not a prediction; the 2030 standard is a proposal | docs/case_study_48_original.md `Executive summary` line 17 and line 43 | not applicable | read | high | |
| C17 | Addendum: "clarified objective" and "derived planning benchmark" (26 percent, 15,600 homes) | docs/case_study_48_addendum.md lines 132 and 895 to 896 | not applicable | read | high | |
| C18 | Pages 7 and 8 label the objective as a forecast (eyebrow, title, chart tag, source line) and notes already warn against the word | docs/capstone/deck/zava-forward-cowork-v2-draft.pptx pages 7, 8; docs/capstone/source/slides.json records `S05` | not applicable | python-pptx read | high | Only these two pages use the word for the objective |
| C15 | Route 730 s, buffer 50 s, reserve 120 s, slot 900 s | docs/capstone/source/slides.json `presentation_route`; docs/capstone/source/review-2026-12-03.md | not applicable | read | high | |

#### Contradictions and Conflicts

* Deck pages 20 to 22 say "gpt-4.1-mini · gpt-4.1"; deployments and runbook say nano (staff) and mini (resident): resolved by primary source (live Azure) to the deployment list.

### Artifact Self-Check

* [x] The user-facing sections explain the result without the Research Record.
* [x] Every question is answered with a canonical evidence state.
* [x] Findings keep their evidence and limits together.
* [x] Every codebase finding has a C ID and location; no external web evidence was used.
* [x] The cycle records three waves, reflections, dispositions and a re-entry decision.
* [x] Method, extensions, participation and prior knowledge are recorded.
* [x] Convergence selects one recommendation.
* [x] Decision groups and provenance are recorded.
* [x] Disposition, readiness, blockers and next action are complete.
* [x] Read-only held; no secrets recorded (the tenant sign-in address is omitted).
* Checked sections: all
* Missing or limited sections: resident app runtime model variable not available
