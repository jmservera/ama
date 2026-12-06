---
title: Capstone Authoring Source
description: Complete native-template and JSON editing contract, retained media and technology-decision evidence
ms.date: 2026-12-04
---

## Source Authority

The current source is schema 3 with 68 slide records. The order of the
records in `slides.json` is the physical
order of the deck: the pitch route first (pages 1-29), then additional content
(pages 30-32), the Q&A holding slide (page 33), the question index (page 34)
and the appendix (pages 35-68). `presentation_route` holds
the 25 spoken steps for a 40-minute interview: 18:30 of content including
the demo, a 0:30 buffer and 21:00 for questions. `sections` names the PowerPoint
sections. The pitch is not a custom show; pressing F5 plays every slide in
order. Skip page 9 in the default spoken route. Delivery history moved to
page 68; its stable slide part and all prior link destinations are retained.

The [speaker script](../pitch/speaker-script.md) is generated from
`presentation_route.steps` and embeds the entire
[demo runbook](../demo/runbook.md), rebasing its links for the pitch folder.
The route owns the spoken text and time budget. Slide `revised_notes` retain
technical evidence. The manifest keeps the original `TIMING` lines as
provenance, but the builder strips them (`notes_clock_revision`) and writes one
`PITCH CLOCK` line per note, so the deck carries a single clock. Spoken lines in
notes use GBP; protected USD workings stay as dated source units.

All original action destinations stay fixed. The builder maps baseline note
references and visible baseline index and topic labels to the current
physical order. Update authored physical references and the asset catalog
when pages move. B28 uses baseline part 54 and appears on page 62, with its own slide/notes relationships,
count/title metadata and copied fixed navigation. It sits after the question
index and the answers B01-B27 but is not a new clickable entry on the dense legacy QX index.
Use its direct page number or the custom show. Do not edit the generated PPTX
to add it again.

Nine pages were added in versions 3 and 3c as parts 57-65, each with its own slide and
notes parts. A record's position in `slides.json` is its physical page, and any
page may sit anywhere: the builder reorders the package from the manifest and
rebuilds the PowerPoint sections from `sections` (each entry names the first
part of its section). A record gives `baseline_number` 54 (native
frame) or 28 (a text copy of the options page) and may list `drop_ids` to remove
template shapes and `index_links` to link text rows to pages. The spoken
new pages (6, 7, 16, 23, 28 and 29) carry no navigation chips. Part 66 is the
unspoken Q&A holding slide and links to the question index. Appendix pages
64-66 keep only the return and index chips. To move or add a page, reorder or add a record,
update `presentation_route` and `sections`, and rebuild: the guards check each
added page's position and section against the manifest.

The [3 December review](./review-2026-12-03.md) owns the current change map,
GBP arithmetic, evidence checks, pilot placeholders and validation limits.
The [1 December review](./review-2026-12-01.md) records the earlier CxO story,
fresh GitHub denominators, actual model bindings, public arXiv status and
Foundry conversation finale. S13/page 15 is now the main-route agent
architecture: it reuses a native page without moving any physical target.
The 2 December AI grounding update kept the 56 pages (since extended to 62) and the 15-minute
budget. S13/page 15 now draws the five runtime agents, their task helpers, the
law store grounding and the other information sources as native shapes (no new
media). In that revision, S15/page 17 carried the Foundry evaluation result
(21 of 30, 70 percent, one corpus), and S21/page 25 listed the demo-bypassed
gates. The current route moves those qualifications to pages 27 and 23 and
repurposes pages 17 and 33 for the autonomy ladder and pilot contract.
The editable Mermaid source and text equivalent are in
[agent graph](./diagrams/agents/text-equivalent.md). Route seconds moved from
S06, S08, S09, S11, S14, S19 and B28 to S13, S15 and S21 in that earlier plan.
Its 670 narration seconds are superseded by 640 narration + 110 demo seconds,
then the buffer and questions above.
The [27 November review](./review-2026-11-27.md) retains history coverage,
current-source versus dated-live evidence, the full assessment challenge and
validation limits. No architecture, deployment, model or financial authority
changes through this authoring update.

| Input | Responsibility |
| --- | --- |
| [baseline.pptx](./baseline.pptx) | Immutable snapshot of the actual owner-supplied 54-slide deck at this reorganization; native layouts, sections, media, relationships and untouched content |
| [slides.json](./slides.json) | All 62 records/notes, immutable baseline mapping, deployment insertion, appended B28, the six version 3 pages at their physical positions, demo-first custom show, exact text/bounds and spoken narration |
| [Dated Azure cost model](./azure-cost-model-2026-11-27.json) | Public-rate meters, full low/high platform assumptions, visible allowances and proposed protected AI pools; not an invoice, spending authority or live control |
| [assets/catalog.json](./assets/catalog.json) | Captured media in `media`; future-logo, journey and architecture projections in `additional_media`, with exact usage and SVG/native/PNG hashes |
| [assets/media](./assets/media/) | All 36 original embedded media files, not flattened pictures of whole slides |
| [Official product icons](./assets/official/README.md) | Fabric and Power BI source SVGs, native PNG derivatives, permitted-use guidance and archive provenance |
| [DT resident journey](./diagrams/discovery-journey/text-equivalent.md) | Editable Excalidraw, same-geometry SVG/PNG, deterministic generator and provision-linked method/pain/gain/decision trace |
| [Runtime agent graph](./diagrams/agents/text-equivalent.md) | Mermaid source and text equivalent for the five agents, task helpers, law store grounding and information sources drawn as native shapes on main page 15 |
| [Application and Azure architecture views](./diagrams/architecture/text-equivalent.md) | Original CxO Excalidraw for main page 13; full deployment frame on main page 14; complete Bicep-grounded Azure source plus core frame for B10/page 45; native renders, generator, icon rights and explicit trust/acceptance limits |
| [Invoke-Capstone.ps1](../../../tools/capstone/Invoke-Capstone.ps1) | Current ExportSource, Build, Verify and native Render entry point |
| [Native shape helper](../../../tools/cowork-native-recovery/Invoke-StoryReview.ps1) | Existing XML/native-shape functions used by the current builder; its historical standalone workflow is not the current build command |
| [validation.json](./validation.json) | Compact delivery/verification receipt, not another build input |

The baseline hash is pinned in the manifest. The delivered PPTX is an output,
never an implicit fallback input. A complete rebuild needs the native baseline,
JSON, catalog, all referenced media and both scripts above. The old 18-slide
authoring inventory does not recreate the current deck.

### Public package metadata cleanup, 4 December 2026

The owner approved removal of collaboration-history metadata from the current
delivery, pinned baseline and three historical/working packages. The original
inputs remain in the verified private backup. The public baseline is now a
labelled sanitized derivative with a new manifest pin, not the byte-identical
original supplied earlier.

The [metadata sanitizer](../../../tools/capstone/sanitize_metadata.py) removes
`ppt/changesInfos/` parts and their package relationships/content-type entries.
Slides, speaker notes, media, navigation and every other package member remain
byte-identical to each package before this operation. Historical receipts
retain their original hashes; they are not current-file identity assertions.
New builds inherit the sanitized baseline and its new pin.

The [cleanup receipt](../../reference/resources/disclosure-cleanup-2026-12-04.json)
records custody checks and before/after package hashes without the removed
personal values. The exact pre-cleanup current delivery remains in Git at
the recorded original revision; it is newer than the private backup. The
baseline and other selected original inputs were verified in that backup.

On 4 December the owner also retired the obsolete history folder. The
[retirement receipt](../../reference/resources/capstone-history-retirement-2026-12-04.json)
records verified recovery for every selected file, including exact
reconstruction of the sanitized historical baseline. The current build
still uses this source folder's baseline, manifest, media and shared native
helper. Only the cost-evidence path in one note changes in the rebuilt deck;
slide content, navigation and timings do not change.

The retained PDF and its native-render receipt describe the earlier delivery.
No new render or visual/accessibility acceptance is implied by removing
non-rendering metadata. The current package receipt is checked separately.

Pages 61 and 28 now lead with about GBP 1 per home a year (GBP 0.61-1.15) and compare an illustrative GBP 9.6k-17.9k annual technology
scenario with conditional grant claim equivalents. It assumes 20 tasks per
home per year across 15,600 homes and excludes the platform's existing model
allowance before adding inference. Full pilot cost is an explicit placeholder.
Detailed platform and model-policy evidence remains in the source model and
on pages 5 and 60. The cost-model hash is recorded in the delivery
receipt and its arithmetic/pool allocation is checked against the slide source.
`delivery_snapshot` freezes the repository-wide 1 December GitHub counts and
their SHA/time scope; S06 displays those counts rather than mixing them with
a stale Project 7 board. Those activity counts are now appendix depth.
The panel cut opens a citation on the assessment-preparation answer and
returns to the owned action. The extended cut retains the Foundry receipt.
Day-of preflight and rehearsal remain separate checks.

The owner-requested `azure_cost_summary` marker on S05 permits only two fixed,
source-derived text additions and an appended planning note on physical page 5.
The original financial shapes, arithmetic and notes stay intact. The builder
rejects arbitrary elements, replacements, images or revised financial notes on
that page; the receipt reports the approved additive page separately rather
than claiming all six financial pages are byte-identical.

The fixed `audience_copy_revision` additionally translates visible historical
USD amounts at GBP 1 = USD 1.3028 (BoE table for 1 December, checked 3 December)
and removes internal identifiers from audience copy. Source notes retain the
original figures and units. Geometry, actions and original financial inputs
remain protected; the verifier compares against this explicit display-only
transformation rather than claiming unchanged visible currency. The same
revision rewrites the objective wording on pages 4 and 5 (objective, target,
workload forecast) and the model names on pages 19 to 21 at build time; the
`title` and `notes` of baseline records keep the baseline wording as provenance,
and a test checks the delivered deck and notes instead.

`appendix_route` owns the separate six-minute "Discovery and UK sovereignty"
custom show and its timed SAY text. It is the only custom show.
The secondary route never extends the pitch or consumes
its question reserve. It reuses existing appendix pages without moving physical
pages or original action destinations.

### Retained deployment insertion and reference route

Schema 2 inserts `S11A` at physical page 14, immediately after `S11`.
`number` is the current physical position, `part_number` is the stable
OOXML slide/notes part identity, and `baseline_number` selects the immutable
template. Existing parts 1-54 keep their names, IDs, actions and destinations;
new part 55 uses template 12. Schema 3 additionally supports only the declared native B28 appendix and the
validated pitch route, not arbitrary templates or a new baseline pin.

In the current deck, pages 1-29 are the pitch, pages 30-32 are additional
content, QA is page 33 and QX is page 34. B01-B31 are pages 35-65, B32 (demo model selection, part 67) is page 66, B33 (model price and data residency, part 68) is page 67 and S06 is page 68.
Original pages 15-59 keep their codes; later insertions move their physical positions, which the builder maps.
The native product section includes the new slide. Original `TIMING` lines
remain source provenance; `CURRENT ROUTE TIMING` adds the operative 45-second
shift, giving the historical 24:30 reference route. The 15-minute custom show above
supersedes that plan for this pitch.
Pitch pages keep their baseline photographs, icons and diagrams: use the `text`
layout (in-place replacements) wherever the baseline structure fits, and rebuild a
page natively only with the designed card, arrow and band vocabulary. A cover is
not a text wall. The presentation tests fail if a text-layout page drops a baseline
shape or the cover exceeds 30 words.
Financial graphics/arithmetic are untouched. Explicit index/topic/answer labels
are incremented without changing fonts, geometry or targets, including cost-page
footer numbers. Cost notes permit only the existing fixed status/navigation
corrections plus deterministic page-reference and current-route metadata;
no general cost-note edit permission is added. The fixed additive Azure summary
and appended planning note on page 5 are the explicit 27 November exception.

## Earlier autonomy and product-story reviews

The following dated reviews preserve the reasoning available then. They do
not override the current source and dated-live reconciliation in the
[27 November review](./review-2026-11-27.md), including Quality's source-coded
proactive L4 review flags and the completed exploratory study.

The [CxO/story continuation](./review-2026-11-08-cxo.md) brings the architecture,
coded workflow and exact autonomy reasoning onto current main pages 27/13/15/15.
It aligns B04/B10/B19/B20 questions and corrects B27's stale "designed money
limits" wording against current source. A conceptual state-flow is not a
deployed LangGraph runtime, and prepared improvements do not demonstrate live
listening/composure or a higher score.

The [8 November review](./review-2026-11-08.md) records the exact requested
versus current autonomy, partial original task breadth, reactive/proactive
proposal surfaces, employee/resident follow-up channels and design-thinking
decisions. Decision 1 is historical #58 feasibility and a pending current
scoring rebuild, not the current five-helper generative engine. The optional
resident site is an added channel, not an original mandatory-portal request.

The review includes the fully retrieved dated Project 7 snapshot and a
refresh recipe. Update changing figures and source/live evidence before final
delivery; board Done includes not-planned work. Regenerate the deck and pitch
from the manifest, never by hand-editing the generated notes.

The later 8 November study update is on current pages 32/46 and their index
entry. It credits coauthor Isabel Cabezas Martin's execution/data collection
and distinguishes the OSF-registered base from the active unregistered
exploratory amendments. Selected 21/default 12, three models/five arms,
F1-F10 plus CR1 and all three implementation epochs are explicit.
Owner-reported completed steps are not independent replicates, a single
frozen implementation or newly reported efficacy results. The
[paper's current record](../thought-leadership/everything-but-the-software/README.md)
supersedes older paused/prospective status without rewriting its history.

## AI Consumption Evidence (#432)

The [dated source-only Tokenomics drafting insert](../../reference/resources/ai-tokenomics.md#pitch-drafting-insert-2026-10-31)
provides proposed slide/Q&A wording for the existing ledger extension, finite
dispatch limits, recoverable human review and billing-led accepted-outcome
report. It is not an applicable price, bill, measured cash value or live approval.
OD-51, actual reconciliation and an authorised held-out batch remain missing.

30 November (#2623): B27's spoken step and DOCUMENT JUDGING card, and B26's
answer, add the Decision 1.1 `gap_check` point (small typed decision model for
yes/no document checks, chat model for narrative; measured tokens only, Cost
Unknown). B25 is a protected financial page and keeps its notes. Route seconds
moved B27 +10, S18 -5, B28 -5, so the 13:00 budget is unchanged.

The old brief is now historical. Integrate approved wording through
`slides.json` and regenerate the deck/notes/question bank under this guide;
do not hand-edit generated pitch outputs or alter protected cost arithmetic.
This source-only delivery changes no generated deck, slide notes or rehearsal.

## Agent Observability Roadmap (16 November)

This section preserves the 16 November decision. The
[1 December reconciliation](./review-2026-12-01.md#demo-review-and-foundry-ending)
supersedes its no-live-integration state: project-tagged OTLP spans and
conversation metadata now exist, optional redacted trace content is enabled,
and rolling counters recovered. Agent 365 adoption remains conditional.

S20/S21 (physical pages 33 and 25) and B27 retain the native structure and add
Agent 365 only as a conditional enterprise inventory, identity/lifecycle and
Defender/Purview oversight proposal. The
[roadmap register](./roadmap-recommendations.md#content-free-diagnostics-and-conditional-enterprise-oversight)
reuses the completed 16 November research, records its mandatory-content/
caller-identity conflict with content-free diagnostics, and keeps supported
redacted-payload/feature-parity, privacy, tenant, license and ingestion gates
unresolved. No chain-of-thought capture or SQL/domain authority replacement
is proposed. The current PRD remains unsigned.

The owner selected OTLP first and deferred the direct Azure Monitor exporter
after installed exporter 1.0.0b59 revealed implicit hostname/locale metadata
and secondary SDK/control-plane traffic. No Azure Monitor/Application Insights
or Agent 365 integration is claimed. The parent supplied P02 offline evidence: 20 core, 77 worker and
9 HTTP/core-composition cases passed, with strict types for core/agents/API.
Real-SDK tests cover audit joins, failure, physical-thread lifecycle,
worker/post-back and keep-alive isolation. These checks do not establish live
collector/model/backend coverage, accepted SLOs, full gate or independent review.

Use the existing native Build/Verify and Linux preview route, inspect pages
26-29 and B27, and regenerate the matching deck, PDF, pitch and compact
receipt together. The receipt records current checks, not inherited metrics
or acceptance from earlier reviews. Native PowerPoint and direct keyboard/
assistive-technology acceptance remain unperformed unless separately evidenced.
That 16 November revision preserved 55 slides and 108 jumps. The 65-page
panel revision had 120 actions. The Q&A holding slide adds one action to
open the index on page 34; the existing links still target the same slides.
Preserve the immutable baseline and all six protected financial records.

The 16 November rebuild also repairs six stale architecture SVG/native catalog
pins left after the 13 November metadata refresh (commit `1ccfae43`). Current
editable models were compared with the formerly pinned versions: all visual
elements, geometry and content are identical after excluding source/evidence
metadata and links. PNG bytes remain unchanged. This pin repair does not refresh
the diagrams' dynamic evidence locators. A later exact-HEAD control at
`723d502` reproduced both generator failures and the same four architecture
test failures (7/11 pass), including stale importer/sensor-consumer evidence
and executive/technical SVG native-source bindings. The observability patch
adds hash/line drift to referenced agent/API guides and assistant source, plus
API server/core AI references in the root views; it introduces none of these
six failure statuses. No broad diagram regeneration was performed because it
would also refresh unrelated baseline provenance. The failures remain explicit
in the compact receipt and are not waived by a successful native package build.

## Make An Edit

Edit [slides.json](./slides.json), selecting a record by physical `number`
and checking its `code`. Several main-story IDs have progressive build pages.

* `layout: baseline` retains native slide geometry from the pinned template.
* `layout: native` defines replacement content in `elements`, with retained
  header IDs in `keep_ids` and `headers`. Measurements are inches and points.
  Editable diagram primitives include `ellipse`, `roundRect`, `can` and `line`.
  A `polygon` has at least three `points` in 0-100 local coordinates; a `pie`
  has two distinct clockwise `angles` in degrees from 0 to less than 360.
  Optional `stroke`/`stroke_width` define a hex outline and its point width;
  `valign` is `t`, `ctr` or `b`. Invalid geometry, bounds or styles fail the build.
* `layout: text` makes uniquely matched text replacements; optional `box`
  changes only the identified frame bounds, not its native action target.
* `notes` retains the captured original. When present, `revised_notes` owns
  the current notes and takes precedence; original timing lines are retained.
* `sources` lists repository evidence required by a revision. A path is not
  proof that the underlying claim is current, approved or observed.
* `images` references catalog asset IDs with contained placement and alternative
  text. The builder preserves aspect ratio and verifies original/derived hashes.
  A journey asset's `source_native` and `source_native_sha256` also bind the
  editable Excalidraw; it is not replaced by a flattened image-only source.
* `content_date` dates generated pitch metadata; it is not legal or provider
  currentness verification.

Keep physical slide order, native link objects, source/version labels and
approval boundaries unless changing them is a separate explicit task.
New native layouts use the manifest and retained template headers. Change the
template pin only for a deliberate structural/template revision, never merely
because a generated content layout changes. Repeat validation for either case.
Do not silently re-export from the delivery file or replace the source JSON
with `ExportSource`: that initialization action starts from the 54-slide baseline,
not the current roadmap and prior content revisions.

Edit media only with a documented origin and reuse right. Update its catalog
hash deliberately and rerender every affected page. Asset extraction preserves
the supplied bytes, not an undocumented original photograph URL, generation
prompt, licence or subject consent. Those gaps are explicit in the catalog;
repository clearance is not universal new-publication clearance.

## Build And Review

Use the [root build commands](../README.md#rebuild). Every run writes to an
explicit external directory and checks:

* The pinned template, complete ordered manifest and every media input
* Exact expected package bytes from the 292-member sanitized baseline and the
  current manifest's declared media, slides and relationships; the removed
  collaboration-history part is not a build input
* All 62 nonempty note blocks, one pitch clock per note and exact custom-show order
* Native navigation actions and unique shape IDs
* The six protected cost slides on pages 5, 10, 29, 34, 38 and 54; all financial
  evidence remains unchanged. Default protection permits only fixed
  navigation-note corrections. The owner-approved 8 November status-only
  revision permits a closed list of words/notes on baseline parts 21/52
  (physical 22/53), never calculations, other text, geometry or actions;
  current-route timing metadata does not change the original duration slots

The present baseline contains 108 fixed slide-jump actions. Preserve their
actual targets; neither their labels nor an older review establishes dynamic
Last Slide Viewed behaviour. Native viewer/keyboard interaction still needs
direct acceptance testing.

Native Windows Render produces a PDF and 62 PNGs plus measured text bounds.
The historical [Linux visual refresh](./review-2026-10-30.md#illustrated-visual-refresh-on-linux)
used the explicitly separate preview route below: all 54 pages rendered,
108 PDF jumps verified, all text present in 215 revised frames and the 40
untouched page renders pixel-identical to the Linux before-render.
These are not native PowerPoint bound metrics or accessibility acceptance.
Inspect changed pages and relevant neighbours, fix findings, and rerender.
The earlier
technology-page review had seven findings corrected. A later reader review
corrected inherited legal/forecast, navigation and demo-fallback passages and
opening inconsistencies. The legal-status page is the sixth visual revision.
The 29 October export had zero revised-text overflow and 264 inherited warnings.
The earlier 30 October roadmap export had zero revised overflow and 234 inherited warnings.
The earlier owner-corrected product/DT/future native export had zero revised overflow and 231 inherited warnings;
they are not erased or described as accessibility acceptance.

See the [dated review](./review-2026-10-29.md) for original findings and
qualitative coverage of all 20 criteria. Cost-slide graphics and arithmetic
remain unchanged; the historical note exceptions on baseline pages 37, 41 and 57 correct only
false Last Slide Viewed instructions. The builder checks that exact exception.

The [30 October review and owner correction](./review-2026-10-30.md) preserves
both the earlier candidate and the corrected product-first story. Page 8 explains
evidence -> hypotheses -> maps -> design/test; current page 12 shows the DT Coach's
resident journey. Pages 15 and 18 describe the built Workbench and bounded file/CLI
adoption. Fabric and Power BI are not current components: page 24 proposes
future history, measures and preview ontology context; page 33 separates current
verification, analytics comparison and an independent context experiment.
The [full proposal register](./roadmap-recommendations.md)
retains the reviewed families and conditional enterprise oversight proposal. This is not a
commitment to every option, a purchase or a new approved product requirement.

Captured `media.slides` records describe baseline usage; retained media can
remain necessary to reproduce the pinned baseline even when a revised layout
no longer displays it. `additional_media.slides` is verified against actual
generated relationships. Original 36 inputs remain unchanged. The two official
icons are placed only on future page 24. The DT journey is placed only on page
16; keep its native/SVG/PNG/generator/text-equivalent files together. The current
PNG is a local native `@excalidraw/cli` export of the editable 1600 x 560 scene,
not the earlier PowerPoint rasterization. No account or upload was used.
The slide owns its title, status and safety boundary; projected cell text is
20.2 pt and the proposed human-role labels are 15.4 pt. Page 45's complementary
value-proposition canvas uses editable native PowerPoint sectors and text.
Direct resident/staff and
projection/accessibility acceptance remain unperformed.

The architecture images are placed on pages 13, 14 and 43. Page 14 uses the
wide native `deployment` frame, including supporting services and gated options.
Page 43 uses the native `core` frame, not a scaled full poster.
Keep the complete Excalidraw/SVG/PNG, core/deployment derivatives, generator and text
equivalent together. Local Excalidraw CLI with existing Chromium generates
the PNGs; no account/upload or remote image model was used. The catalog pins
both source models and their exact derivatives. New package member names
reuse the builder's existing `roadmap-*` additional-media convention; this
internal prefix does not classify an architecture as future or deployed.
The full view's PaaS services are outside the VNet; production/background/
resident options remain distinct from the selected shared-API source view.

Build and Verify also generate current main-route speaker notes and appendix
Q&A under the run's `pitch/` folder. Publish the matching PPTX/PDF and those
two Markdown outputs together after review. Retain dated review evidence;
do not commit all temporary renders. The compact receipt binds the candidate
to the baseline, manifest, media catalog, builder and shared native helper.

The four text-source hashes use UTF-8 bytes of the manifest, media catalog and
two scripts with CRLF and lone CR normalized to LF. BOM and every other byte,
including significant whitespace and final newlines, are preserved; invalid
UTF-8 fails explicitly. The root `.gitattributes` already requires LF text
checkouts, so no additional rule is needed. Binary delivery, template and media
hashes remain exact, without normalization. Run Verify against the actual candidate and regenerate
the receipt from its successful report after any source change. Substituting
digests without verifying the source-to-delivery binding is not validation.

### Linux Preview

LibreOffice and Arial-compatible fonts are required. The preview refuses an
existing destination and never substitutes for the Windows Render action.
From the repository root, use a fresh external run:

```bash
Run="$(mktemp -d /tmp/ama-capstone-XXXXXX)"
python3 -m venv "$Run/venv"
"$Run/venv/bin/python" -m pip install -r tools/capstone/requirements.txt
pwsh -NoLogo -NoProfile -File tools/capstone/Invoke-Capstone.ps1 -Action Build -RepoRoot "$PWD" -OutputDir "$Run/build"
"$Run/venv/bin/python" -m tools.capstone.render_preview --input "$Run/build/zava-forward-cowork-v2-draft.pptx" --output-dir "$Run/preview"
```

The preview writes the matching PDF, 62 slide PNGs and a compact report with
source/PDF hashes. LibreOffice drops these slide-jump actions on import, so the
tool reads actual shape bounds, slide order and destinations from the candidate
PPTX, reconstructs the fixed PDF links, then verifies every destination and hit
region after saving. Differing destinations may not share a click region;
ambiguous overlaps fail before and after saving. The B04 index frame moves
up by 0.07 inch, retaining its font, height and destination while clearing B05.
Unsupported navigation fails explicitly; dynamic history
is never invented. Native PowerPoint viewing and direct keyboard/AT acceptance
remain separate checks.

Focused regressions:

```bash
pwsh -NoLogo -NoProfile -File tools/capstone/Test-NativeShapes.ps1 -RepoRoot "$PWD"
pwsh -NoLogo -NoProfile -File tools/capstone/Test-SourceHashes.ps1 -RepoRoot "$PWD"
pwsh -NoLogo -NoProfile -File tools/capstone/Test-DeckInsertion.ps1 -RepoRoot "$PWD" -CandidatePath "$Run/build/zava-forward-cowork-v2-draft.pptx"
PYTHONDONTWRITEBYTECODE=1 "$Run/venv/bin/python" -m pytest -p no:cacheprovider -q tools/capstone/test_render_preview.py
node docs/capstone/source/diagrams/discovery-journey/build-resident-journey.mjs --check
node docs/capstone/source/diagrams/architecture/build-architecture.mjs --check
node --test docs/capstone/source/diagrams/architecture/test-architecture.mjs
```

The current manifest explicitly names
`cost_status_revision: owner-approved-2026-11-08-status-only`.
The builder's fixed exception is absent by default and rejects any other
revision name. Verify compares the entire cost slide/note against only those
fixed substitutions and deterministic route metadata, and reports the exception instead of claiming all six
raw slide bytes are unchanged. Run the negative guards against a built candidate:

```powershell
./tools/capstone/Test-CostStatus.ps1 -RepoRoot $PWD.Path -CandidatePath "$Run/build/zava-forward-cowork-v2-draft.pptx"
```

The tests reject an unapproved revision, altered numeric text, geometry and
extra note words. This is authoring permission, not spend or operational
financial approval.

Use `Test-SourceHashes.ps1 -SemanticOnly` before regenerating the receipt.
Run its default mode afterward to check all four canonical source bindings and
the exact delivered PPTX hash against the verified receipt.

To regenerate a journey derivative, run the generator without `--check`, then
use `excalidraw render` locally with `--padding 0 --scale 1.5 --max-width 2400
--max-height 840 --fonts-url none`. Supply `--browser-path` if the existing
Chromium/Chrome binary is not on PATH. Render externally, inspect the result
and deliberately update all three catalog hashes before rebuilding.

## Technology Decisions

These are source-backed presentation explanations as of 2026-10-29, not new
ADR approvals, current provider-price checks or production acceptance.
"Not selected" describes this baseline, not universal product inferiority.

| Choice | Why / alternative not selected | Value And Revisit Test |
| --- | --- | --- |
| Shared Container Apps API | [ADR 0002](../../adrs/0002-pilot-readiness-architecture.md) favours fewer operating/state/retry boundaries; AKS and five independently deployed assistant workers add unproved operating need | Hypothesis: simpler controlled delivery. Split only for measured isolation, scale, long-running work or recovery requirements; page 43 |
| Azure SQL + Blob | [ADR 0002 data-store appraisal](../../adrs/0002-pilot-readiness-architecture.md) keeps transactional state/audit separate from file bytes. Shared JSON has concurrency weaknesses; Cosmos is a less direct fit for the retained relational gates. PostgreSQL remains a portability alternative needing audit/control engineering | Test correct transitions, version binding, persistence and recovery; no measured platform superiority claimed; page 43 |
| Entra plus API authorization | [Identity learning](../../adrs/0002-pilot-readiness-architecture.md) separates authentication from server-enforced role/case/field scope; shared passwords or browser hiding are not equivalent controls | Reduce duplicate identity handling without transferring professional or resident authority; page 43 |
| Rules before AI | [Deterministic ranking](../../adrs/0002-pilot-readiness-architecture.md) retains policy, arithmetic, freshness and release checks. Model-owned queue order or approvals were not selected | Reproducible decisions and explicit owners, not a claim of validated fairness or savings; page 17 |
| Conditional Decision 1 and generative inference | [Model-fit research](../../ideas/typesafe-system-one-agent-fit.md) and [behaviour specification](../../reference/research/decision-1-behaviour-specification.md) separate supplied-candidate/binary support from narrative generation; an exact field may only need a parser | Compare held-out quality, all review/correction effort, latency and complete cost; abstain or retain simpler work when benefit is unproved; page 37 |
| Owned chat threads; memory separately gated | [ADR 0004](../../adrs/0004-per-user-agent-chat-and-memory.md) retains case/subject isolation rather than shared case memory or automatically adopting preview managed memory | Follow-up help is conditional on privacy, retention and evaluation. Thread continuity is not persistent memory approval |
| Source-backed regulatory cards; conditional chat | [ADR 0005](../../adrs/0005-regulatory-compliance-assistant.md) does not make chat or fine-tuning the legal clock. Deterministic cards remain the comparator and manual path | Better source navigation must demonstrate comprehension value; currentness and named legal approval remain separate |
| IoT Hub Basic plus private Event Hub adapter | [ADR 0003](../../adrs/0003-journey-derived-capabilities-runtime-fit.md) and [IoT synthesis](../../reference/research/iot-sensor-analytics-research-plan.md) separate device identity/one-way intake from private keyless consumption. Standard device-control features and a complete streaming estate are not automatically needed | Bounded synthetic engineering is not live device, calibration, consent or safety evidence; page 52 |
| Selective Fabric analytics later | [Fabric assessment](../../reference/research/microsoft-fabric-fit-assessment.md) preserves reporting requirements, SQL ledger/workflow authority and a governed SQL/history + Power BI comparator. Dedicated always-on Fabric and operational SQL replacement are not recommended on current evidence | Potential reusable cross-source history, shared measures and repeated-report preparation. Require a named workload, approved data projection/capacity and a favourable quality/effort/freshness/full-cost comparison; page 53 |
| OTLP first; enterprise Agent 365 separately gated | [16 November assessment F4-F6](../../reference/research/reports/2026-12-04/tracking-retirement/evidence/research/2026-11-16/agent-observability-agent365-research.md) separates operational traces from SQL/domain audit and enterprise oversight. Owner deferred direct Azure export after exporter 1.0.0b59 metadata/secondary-traffic findings | Validate content-free traces without a live-backend claim. Agent 365 inventory, identity/lifecycle and Defender/Purview value needs supported redacted-payload/feature parity, privacy, tenant, license and landed-ingestion proof; pages 24-33 and B27 |

Fabric mirroring does not inherit application permissions or automatically
retain the business-event/audit history. Fabric SQL ledger-creation limits
are not the same as the eligibility of current ledger tables for mirroring.
Capacity, private routes, licensing, source load and operations belong in the
cost comparison. The earlier USD 700 ceiling is not new Fabric funding; its
recorded execution authority expired, and current all-in headroom remains
Unknown/Blocked. No purchase, trial activation or data export follows.

The [current agents guide](../../../src/agents/README.md) retains a critical
unsupported-claim-with-valid-citation counterexample. Model feasibility,
human reviewer effectiveness and incremental benefit remain different claims.
Current source structure is the [five src distributions](../../../src/README.md),
not the retired application directories or five autonomous workers.