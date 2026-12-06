---
title: Capstone Working Set
description: Current presentation, reproducible sources, pitch, demo and rubric inputs
ms.date: 2026-12-06
ms.topic: how-to
---

![Capstone rubric score](/.github/rubric/scores/badge.svg)

The badge shows the latest recorded [capstone rubric score](/.github/rubric/README.md).


## Start Here

New to the project? Read the [panel orientation](./pitch/panel-orientation.md):
one page on the argument, the pages, where to find more depth and what is not
proven yet.

Open the presentation and press F5 on page 1. The deck is in speaking order:
pages 1 to 29 are the pitch, and pages 30 to 32 are additional content. Jump
to page 33 (Thank you / Q&A) after the close. The question index is on page
34 and the appendix starts on page 35. The pitch runs in five
blocks for a 40-minute interview that includes the questions.

| Block | Pages | Planned |
| --- | --- | --- |
| Context, problem, stakeholders and stakes | 1 to 6 | 2:55 |
| Options, architecture, trade-offs, evidence and the recommendation | 7 to 24 (skip 9 by default) | 10:35 |
| Demo | 25 and the executive cut | 2:00 |
| Risks, limitations, cost and the close | 26 to 29 | 3:00 |
| Questions and discussion | 33, then 34 onwards as needed | 21:00 |

Planned content ends at 18:30 and a 0:30 buffer follows. Mervyn's panel
guidance (received 3 December) says the interview includes the questions, so
the pitch is the opening of a conversation, not a script that fills the slot.
The 60-minute calendar block is not a confirmed speaking slot.

### This version in detail

The full 68-page deck and PDF are the source-backed package. The question
index on page 34 carries the current numbers. The deck includes:
who we built for, with Aadi Kapoor's portrait and icons (page 6), a chip-free
options copy (page 7), one question end to end (page 15), how the answers are
measured (page 22), what it costs by service for the pilot and for production
(page 27), a chip-free value copy (page 28), and in the appendix a resilience
table (63), how it was built (64), the evaluation runs (65), how the demo language model was chosen (66), model price and data residency (67) and delivery history (68).
Pages 4 and 5 call the EPC C aim an objective and keep "forecast" for the
15,600-home workload. Model names follow the deployed models. The pitch is not a
custom show; "Discovery and UK sovereignty" is the only one, and it takes six
additional confirmed minutes (its timed chapters are in the integrated script;
do not spend the question reserve on it). B28 is part of the
[manifest](./source/slides.json) and builder, so a clean rebuild preserves the
measured Tokenomics evidence.

Page 5 also shows the full Azure planning range, including AI; appendix page 68 shows
the 3 December repository snapshot. Page 14 explains the five
business responsibilities, channels and task specialists, with rules,
Decision 1.1 and generative models separated. The executive demo shows an
assessment-preparation suggestion and checks a citation before returning to
the home's owner and next action. Use the map or list without a portfolio
count or grant amount. Keep Foundry for questions or the extended walkthrough.
Use the manual checklist if the suggestion disagrees with the case. The
[live check](../reference/research/issue-2781-live-2026-12-04.md) found that the
model and checklist disagreed about the missing documents.

| Work | Current material |
| --- | --- |
| Orient a reader, such as a panellist | [Panel orientation](./pitch/panel-orientation.md): argument, pitch blocks, depth by topic, what is built and what is not |
| Present or review | [PowerPoint](./deck/zava-forward.pptx) and [matching PDF](./deck/zava-forward.pdf) |
| Edit and rebuild | [Source guide](./source/README.md), [68-slide manifest and pitch route](./source/slides.json) and [immutable 54-slide native baseline](./source/baseline.pptx) |
| Find image inputs and provenance | [Asset catalog](./source/assets/catalog.json), [retained media](./source/assets/media/) and [official Fabric/Power BI sources](./source/assets/official/README.md) |
| Prepare the pitch | [Timed speaker script with embedded demo runbook](./pitch/speaker-script.md), [question bank](./pitch/questions-and-answers.md) and [Tokenomics Q&A brief](./tokenomics-qa-brief.md) and the [demo model selection](./pitch/demo-model-selection-2026-12-06.md) |
| Prepare the demo | [Employee-led demo script](./demo/runbook.md): 1:50 panel cut with assessment preparation and a source check, or a separately confirmed twelve-minute walkthrough |
| Understand the discovery and journey | [DT Coach method, pain/gain and decision trace](./source/diagrams/discovery-journey/text-equivalent.md), [editable Excalidraw](./source/diagrams/discovery-journey/resident-journey.excalidraw) and [PNG](./source/diagrams/discovery-journey/resident-journey.png); main pages 8 and 12 |
| Understand what comes next | [Future roadmap and proposal crosswalk](./source/roadmap-recommendations.md); future Fabric/Power BI and agent-context proposal only on additional-content page 32, after the pitch |
| Understand technology choices | [Decision register](./source/README.md#technology-decisions); main page 17 and deeper appendix comparisons |
| Understand the application and full Azure topology | [CxO concept](./source/diagrams/architecture/cxo-architecture.svg), [new main-route deployment projection](./source/diagrams/architecture/azure-deployment.svg), [full reference](./source/diagrams/architecture/azure-architecture.svg) and [editable sources/text equivalent](./source/diagrams/architecture/text-equivalent.md); main 12/13 and B10/core frame 38 |
| Improve the story and challenged criteria | [CxO/story review](./source/review-2026-11-08-cxo.md); main-route recommendation/state-flow/autonomy, appendix alignment and real rehearsal evidence still needed |
| Review the demo-first refresh | [27 November evidence, narrative and full assessment review](./source/review-2026-11-27.md); retained history, current-source/detailed-live distinctions, costs, study findings and validation gaps |
| Review the current CxO package | [1 December product, architecture and demo review](./source/review-2026-12-01.md); fresh GitHub snapshot, current model bindings, Foundry limits, public paper and all 20 assessment criteria |
| Review the product-argument revision | [3 December change map, evidence and owner decisions](./source/review-2026-12-03.md); options comparison, earned autonomy, GBP value/cost, pilot contract and validation limits |
| Explain UK boundaries and sovereign options | [Dated service matrix and possible migration path](../architecture/environment-region-quota-strategy.md#uk-data-boundary-and-sovereign-migration-options-2026-11-27); public controls, local replacements, preview limits and separate identity/model/provider checks |
| Explain brief fidelity and the evolving product | [8 November autonomy/story review](./source/review-2026-11-08.md): exact requested/current levels, three help modes, historical Decision 1, optional resident access, design-thinking decisions and refreshable progress snapshot |
| Inspect findings and checks | [30 October illustrated visual refresh](./source/review-2026-10-30.md#illustrated-visual-refresh-on-linux), earlier roadmap findings on the same page and preserved [29 October review](./source/review-2026-10-29.md) |
| Recover previous work | [History retirement and restore receipt](../reference/resources/capstone-history-retirement-2026-12-04.json); exact Git revisions, hashes and prior archive accounting |
| Read the published research | [Public arXiv v1](https://arxiv.org/abs/2611.38898v1) and [coauthored source package](./thought-leadership/everything-but-the-software/README.md): completed exploratory study with adverse results and explicit limits; public preprint, not peer-review acceptance |

The PPTX and PDF are drafts for owner review. The PPTX has 68 pages (pages 66 and 67 added on 6 December); the PDF has 68 pages and is a LibreOffice Linux preview with restored slide jumps, not a native PowerPoint export; a Windows Render run remains the native check. Prepared notes, native rendering
and local extraction do not establish rehearsal, human acceptance, measured
benefits or a fresh rubric score.

The 6 December rebuild preserves the owner's annotations on pages 11, 12,
13, 14 and 16 and adds dated answers in the notes. The
[privacy review follow-up](../reference/regulatory/reviewed-updates/2026-11-28-privacy-residency-rai-review.md#owner-note-follow-up-6-december-2026)
records the evidence and unresolved questions. Visible slides, media, order
and speaking timings are unchanged; the matching PDF was exported again
with native PowerPoint. The [validation receipt](./source/validation.json)
binds these deliveries to the current source.

The revised story leads with the legal trigger and money at stake, introduces
employee and resident needs, and compares three options before showing the
owned next action. Earned autonomy, controls and a GBP cost comparison support
the bounded pilot decision. Build counts and the coding study remain
available for questions. Original L2-L4 responsibilities, full task
breadth, trigger mode and accepted live behaviour remain distinct.
No faster retrofit, grant award or resident saving is claimed.

## What To Keep

The [4 December metadata cleanup](./source/README.md#public-package-metadata-cleanup-4-december-2026)
repins a sanitized baseline and removes collaborator-history metadata from
the delivery and selected retained packages. Presentation content is unchanged;
the original inputs remain in the verified private backup.

Keep the complete source package and its builder dependencies. The JSON covers
all 65 slide records and notes; the pinned 54-slide native baseline owns unchanged
layouts, relationships, themes and embedded graphics. JSON alone does not
reconstruct those native designs. Keep the 36 captured media inputs and the
two official future-roadmap icons, each with original SVG and PNG derivative,
and the DT journey's editable Excalidraw, SVG, PNG, generator and text equivalent.
Keep the persona portrait and four Fluent icons in `source/assets/personas` with their
licence text and hashes.
The catalog pins every input and approved new-image placement. Neither Fabric
nor Power BI is a current product component; pages 15 and 18 explain the
agent/task architecture and existing bounded adoption tools without those logos.

Keep the new application/Azure architecture sources together: two editable
Excalidraw models, full SVG/PNG derivatives, the Azure core and deployment projections,
generator, source/rights trace and text equivalent. The CxO map is a logical
application/data view; the Azure view distinguishes network endpoints,
managed services, current source realization and separately gated options.
No picture is a live inventory or compliance/data-residency attestation.

Keep pitch and demo material together with the same deck revision. Do not edit
the generated speaker notes or Q&A independently of the source manifest.
Only actual rehearsal/delivery records should be described as transcripts.

The owner retired the obsolete history folder on 4 December 2026. Its
18-slide brief, old diagrams, handoffs and original findings remain recoverable
through the [finite retirement receipt](../reference/resources/capstone-history-retirement-2026-12-04.json),
not another current build route. The receipt also preserves the earlier
15-export archive accounting without exposing an owner-local absolute path.
The active baseline, media and shared native-shape helper remain in place.
The obsolete six-slide recovery command and one-off reorganization mover
were retired with their history-only inputs.

## Rebuild

From the repository root in PowerShell 7.4 or newer, choose a new external
directory for each build. Build and Verify do not require Office. Render
requires installed Windows PowerPoint.

```powershell
$Run = Join-Path $env:LOCALAPPDATA ("ama/capstone-runs/" + [guid]::NewGuid().ToString('N'))
./tools/capstone/Invoke-Capstone.ps1 -Action Build -RepoRoot $PWD.Path -OutputDir $Run
./tools/capstone/Invoke-Capstone.ps1 -Action Verify -RepoRoot $PWD.Path -OutputDir $Run
./tools/capstone/Invoke-Capstone.ps1 -Action Render -RepoRoot $PWD.Path -OutputDir $Run
```

The run produces a PPTX, native PDF/PNGs, verification reports and synchronized
pitch notes. Review those outputs before replacing the delivery files. Heavy
previews stay outside the checkout. See the [source guide](./source/README.md)
for the editing contract and [compact validation receipt](./source/validation.json)
for the current delivery identity.

On Linux, use the [explicit preview route](./source/README.md#linux-preview)
after Build. It renders all slides with LibreOffice and restores PDF
slide jumps from the actual PPTX. This is not native Windows PowerPoint
validation. The earlier illustrated refresh and its sources remain in history.
The current revision replaces page 31 with the dated legal explanation and
keeps the resident map on page 12 and pain/gain canvas in the appendix. Fixed
question-index destinations are unchanged.

## Rubric Inputs

The [artifact registry](../../.github/rubric/artifacts.json) selects exactly
the current deck path with a 20 MB allowance. It also reads Markdown, text
and VTT material under both `pitch/` and `demo/`. Source inputs and history
are not substitute current pitch evidence. Thought-leadership registration
is unchanged. PDFs and images do not substitute for PPTX speaker notes.

Local checks use the real PPTX extractor and deterministic registry/gate
tests. Hosted scoring uses trusted configuration from base `main`; the new
demo-folder registration takes effect there only after the registry update
is integrated. No recorded score is manually changed.

## Next Work

Rehearse the generated script and its complete 1:50 demo. The 40-minute
interview plan includes the demo and the question reserve; no ten-minute demo
is added to it. Use the longer runbook only when a longer slot is confirmed,
finishing navigation at twelve minutes and preserving its reserve.
The original slide timing lines are historical reference provenance.
Record actual timings, questions and failures only after a run.

Resolve the original image URL/prompt/licence gaps before new external reuse.
Complete the actual live-demo preflight, direct accessibility/navigation and
audience checks, remaining legal/privacy/product gates and the repository's
publication gates separately. The retained buttons use fixed slide jumps;
their historical "Return to caller" wording is not dynamic viewer history.

No deployment, data export, paid inference, spending approval or production
acceptance is part of this revision. The owner requested early publication
through a draft pull request.