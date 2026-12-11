---
title: Project Knowledge Base
description: Entry point and index for the AMA Case Study 48 second brain, routing agents and people to the right evidence for each task
ms.date: 2026-12-10
ms.topic: overview
---

## Purpose

This folder is the project's knowledge base, a persistent second brain for the
Zava Forward research. It gathers the evidence, syntheses, working method and
project memory that agents and people need, and this index tells them where to
look first.

The design follows the LLM Wiki pattern described by Andrej Karpathy: keep
immutable sources separate from maintained syntheses, read a content index
before searching, record changes in an append-only log, and file useful
answers back into the knowledge base so they are not lost in chat history.
Topic hubs work like the Maps of Content used in personal knowledge
management: short pages that point to clusters of related material.

## How to Use This Knowledge Base

Apply the [summary-first retention policy](./method/tracking-retention-policy.md)
(owner decision, 10 December): retain only useful findings, decisions,
constraints and unresolved risks that help future work. Prefer updating an
existing synthesis; add nothing when there is no new context. Working RPI
records, reviews, logs and intermediate attempts stay in ignored tracking or
their approved artifact store, not new per-run reports folders.

The owner-approved [demo-only quick-fix exception](../../src/README.md#demo-only-quick-fix-exception)
(10 December) allows an explicit, per-deployment waiver or deferral of the full
local RPI gate and receipt for a synthetic demo quick fix. Targeted checks,
retained approval and risk evidence, post-deployment smoke checks and rollback
remain required. This is not a production exception or standing permission to
deploy; independent review and applicable hosted CI remain separate gates.

The [10 December priority latency deployment evidence](./research/reports/2026-12-10/priority-suggestion-latency/deployment-live.json)
records the named demo-only rollout. Successful authenticated AI requests took
42.002 s and [29.452 s through the public employee URL](./research/reports/2026-12-10/priority-suggestion-latency/live-timing-public-confirmation.json),
against 78.62 to 88.04 s baseline requests. The
[exact trace comparison](./research/reports/2026-12-10/priority-suggestion-latency/live-traces.json)
includes the new preparation and publication spans and an intervening privacy
validation fallback. Owner manual review remains required before Git push.
On 10 December the owner approved correcting links in the retained priority
RPI plans and change records; their manifests distinguish the corrected copy
hashes from the historical source hashes.

The [priority fallback correction](./research/reports/2026-12-10/priority-fallback-reliability/validation.json)
reproduces a citation-field metadata collision and records the local correction,
actual-value/privacy regressions and explicit validation limits. The candidate
also rechecks stored workflow comparison text when the reader's role changes.
The [owner-approved deployment](./research/reports/2026-12-10/priority-fallback-demo-deploy/deployment.json)
now runs that correction as `priority-fb-78d71f8fb223`, Healthy at 100 percent.
The authenticated smoke verified the new diagnostic field but still fell back
on explanation screening (`withheld_value` / `reason`). The deployed correction
does not establish that all intermittent fallbacks are resolved. Git is unpushed.

The 4 December owner-approved disclosure cleanup removes personal SME routing
from the discovery brief and September research's public derivative, replaces
the Industry Hub note with public comparator sources, and removes internal
provenance from the Tokenomics note. The owner subsequently confirmed that
per-home geography inputs intentionally remain tracked under the
[synthetic-demo disclaimer](../../tools/synthetic-data/retrofit-flow/zava-forward-year-one/stock-geography/README.md):
they are for this repository only, not production or use outside it. Fictional
property attributes remain distinct from real OpenStreetMap map anchors.
The [data dictionary](./research/retrofit-synthetic-data/data-dictionary.md#private-stock-geography-register)
and [local API instructions](../../src/api/README.md#run-it-locally) distinguish
these tracked source inputs from ignored generated working data.
Selected PPTX packages have sanitized collaboration metadata, and the 28 November
deployment export is now a labelled public configuration projection.
Original research and selected inputs were verified against the owner's
private backup. This changes current files, not Git history or published
`main` before review and merge.
The [cleanup receipt](./resources/disclosure-cleanup-2026-12-04.json) records
original hashes, private restore readback and package-content comparisons.

The owner also retired the 63-file obsolete capstone history folder.
The [retirement receipt](./resources/capstone-history-retirement-2026-12-04.json)
records verified byte recovery, prior archive accounting and focused checks.
The [cost workings](./resources/ai-tokenomics.md#recovered-council-comparison-2026-10-24)
and [process explanation](./research/company/agent-request-challenge.md#agents-in-the-retrofit-process-2026-10-13)
remain in maintained syntheses. The current build no longer depends on the
retired folder; only one source citation in a speaker note changed.

The owner also retired the existing `.copilot-tracking/` tree after confirming
a separate private backup. The [consolidation log](./log.md#2026-12-04-retire--tracking-working-tree-and-consolidate-project-knowledge)
summarizes its research, requirements, delivery, assurance and presentation
workstreams without replacing original evidence or regrading older outcomes.
[Project Memory](./memory.md#tracking-and-evidence-2026-12-04) records the
4 December convention, superseded for new work by the summary-first policy
above. Historical originals remain under [reports](./research/reports/). The
[retention policy](./method/tracking-retention-policy.md#2026-12-04-whole-folder-retirement)
and [validation record](./research/reports/2026-12-04/tracking-retirement/validation.json)
give private recovery and validation limits. Maintained citations now point to
the [local evidence collection](./research/reports/2026-12-04/tracking-retirement/evidence/)
and its [source-to-copy manifest](./research/reports/2026-12-04/tracking-retirement/evidence-manifest.json),
not historical Git commits or a missing local tracking folder.
The [original capstone-history RPI review](./research/reports/2026-12-04/capstone-history-retirement/rpi/reviews/2026-12-04/capstone-history-retirement-review.md),
its plan and changes record also remain byte-preserved under reports.
The [local rebuild and redeployment-input check](./research/reports/2026-12-04/tracking-retirement/rebuild-and-redeployment-safety.json)
records a repaired deck-source reference, unchanged executable/data inputs and
the remaining private-data recovery and publication limits.
The [merge evidence supplement](./research/reports/2026-12-04/tracking-retirement/merge-preservation-manifest.json)
maps 28 additional incoming RPI/state records to retained files, preserving
original bytes and identifying the one navigation derivative.

The [1 December staff-grounding follow-up](research/company/agent-request-challenge.md#staff-reference-grounding-follow-up-2026-12-01)
connects staff prompts to bounded versioned LawStore references and the
30-case synthetic evaluation corpus. It records why the absent gap-check trace
did not justify collector changes, and separates the corrected Foundry rubric's
passing scripted-control calibration from the six-question nano pilot
(1/6 accepted), the contract-only replays (2/6, then 3/6 with no new serving
calls), the fresh six-call comparison (still 3/6), and the typed-contract
comparison/reassessment (both 2/6). Remaining semantic failures and the
unperformed live smoke are explicit.
The pilot covers Employee advisory lenses only;
specialist-worker quality and broader acceptance remain unmeasured.

The [8 December chat-reference review](./research/reports/2026-12-08/chat-law-references/rpi/reviews/logs/2026-12-08/chat-law-references-review.md)
records persistent "Open references" navigation to the existing law viewer,
including replies without a cited provision. All 81 focused tests pass.
The [preservation manifest](./research/reports/2026-12-08/chat-law-references/evidence-manifest.json)
maps byte-preserved originals and their original path context. Independent
exact-head review, hosted CI and deployment are not established by this note.
Labelled navigation copies of the plan and changes rebase repository links;
their unchanged originals and both sets of hashes remain in the manifest.
The [deployment observation](./research/reports/2026-12-08/chat-law-references/deployment.json)
confirms the button's source on healthy revision `0000376` and a live read of
the law viewer. A concurrent rollout included the fix; it was not overwritten
with this session's older image. Native popup capture remains a live-test limit.
The [9 December placement follow-up](./research/reports/2026-12-09/chat-law-references-about/evidence-manifest.json)
preserves the approved move into "About this chat" and its 81 passing focused
tests. Its [deployment observation](./research/reports/2026-12-09/chat-law-references-about/deployment.json)
records healthy revision `0000377`, live collapsed/expanded behavior and an
authenticated viewer read. Native popup activation remains covered locally,
not re-observed live; final hosted results are reported separately on the PR.
The [9 December assessment preparation draft report](./research/reports/2026-12-09/assessment-demo-document/evidence-manifest.json)
preserves the PAS 2035-style HTML export research, plan, critique, cancelled
review, post-review fixes and hybrid AI pre-fill/readiness checks alongside the
[43 Twyford Close offline example](../demo/zf-2026-0973/assessment-draft-43-twyford-close.html),
with 120 focused tests passing. Its
[deployment receipt](./research/reports/2026-12-09/assessment-demo-document/deployment.json)
records healthy revision `0000381` on `ca-cutover-test-demo-api` with exact
preserved settings and closed ACR readback.
The [PR #2971 CI correction](./research/reports/2026-12-09/assessment-demo-document/ci-correction/evidence-manifest.json)
records a forced reproduction of the upload-worker/rescan test race,
fixture-local scheduler isolation, the independent review's consent-ordering
finding, and the verified `be6146394` fix (18 focused tests and exact-head
independent review passing). Its
[deployment receipt](./research/reports/2026-12-09/assessment-demo-document/ci-correction/deployment.json)
records healthy revision `0000382` on `ca-cutover-test-demo-api` under the
owner's explicit demo validation override, with the full local gate not run.

The [3 December product-argument revision](../capstone/source/review-2026-12-03.md)
puts the deck in speaking order for a 40-minute interview: pages 1 to 30 are the
pitch (context and stakes, options to recommendation, demo, risks, cost and
close), pages 31 to 33 are additional content, then the question index and
appendix. It leads with the commenced Phase 2 hazard scope and conditional programme
stakes, shows who the product serves, compares three options, traces one demo
question end to end, shows how the answers are measured, states what the platform costs by service for a pilot and for production, and asks for a bounded pilot with a reversal test. The
route plans 21:30 of content, a 0:30 buffer and 18:00 for questions. It uses GBP throughout the audience figures, leads the value
page with about GBP 1 per home a year (illustrative) and returns
from the brief Foundry receipt to the home's owned next action. The blocked-grant
headline requires a verified read model; the count-free fallback invents no
amount. The pilot page proposes 348 homes in Locality B for 16 weeks from 1 February 2027 as an example for the panel to confirm; slot, casting and live preflight remain open.

The [demo baseline specification](../capstone/demo/demo-baseline.md) (issue 2781)
lists every entity, field and value the demo must hold on 14 December, with
its [evidence note](./research/issue-2781-live-2026-12-03.md) and the
[4 December live re-proof](./research/issue-2781-live-2026-12-04.md), the
[second pass](./research/issue-2781-live-2026-12-04-r2.md) and the
[issue 2832 rehearsal evidence](./research/issue-2832-live-2026-12-04.md)
(with the [rehearsal fix report](../capstone/demo/rehearsal-fix-2026-12-04.md)). The
[live cohort read note](./research/2026-12-03-issue-2781-cohort-live.md)
records the sensor cohort misread and fix.

The [issue 2828 live note](./research/issue-2828-live-2026-12-04.md) records
the failing Awaab's Law answer, the retrieval and fallback fixes, and a
per-criterion proven or unproven table.

The [issue 2839 live note](./research/issue-2839-live-2026-12-04.md) records
the chat wait measurements, the unspanned time found, the screening and read
reductions, the wait-budget check and a per-criterion proven or unproven table.

The [live receiver hang note](./research/2026-12-04-issue-2201-live-receiver-hang.md)
(issue 2201) records the receiver hang, lock and collation causes and fixes.

The [issue 2954 ledger row evidence](./research/2026-12-06-issue-2954-ai-ledger-row-consumption.md) records what spends AI ledger rows on the demo (alert-row bursts), the alert row budget guard and a per-criterion table (#2954).

The [issue 2831 map evidence](./research/2026-12-04-issue-2831-demo-map-live.md) records the marker picker, map/list count label, saved-document dialog fix and a per-criterion table (#2831).

The [issue 2769 case tab text evidence](./research/2026-12-04-issue-2769-case-tab-text-evidence.md) records live word counts per case tab before and after folding record details, with unproven items (#2769).

The [issue 2768 r5 note](./research/2026-12-04-issue-2768-live-r5.md) records the live proposals queue order, the finance-hold retry fix and a per-criterion table (#2768).

The [issue 2768 r10 note](./research/2026-12-04-issue-2768-live-r10.md) re-measures the live queue read-only on revision 0000347, adds a logged rejection reason for malformed model replies (not deployed) and gives a per-criterion table.

The [issue 2768 r26 note](./research/2026-12-07-issue-2768-live-r26.md) is a 6,000-row live census on revision 0000370 with a desktop screenshot, an oversize-rescan guard, actionable-first page order and a per-criterion table (#2768).
Its 8 December follow-up separates the case-panel paging timeout, exhausted
1,000-call allowance and unconfigured public simulation on revision 0000374.
It records the timeout correction deployed on revision 0000375 and the applied,
audited 50,000-call, 500,000,000-token renewal with consumption retained.
Both case panels load after a full refresh. A fresh Quality request passed
admission but its returned model response was rejected; generation remains unresolved.
The follow-up hides the optional public simulation card when it is unconfigured,
without hiding errors from a configured simulator. It is deployed on revision
0000376 and verified on both reported cases after a full refresh.

The [issue 2784 note](./research/issue-2784-live-2026-12-04.md) records the live demo baseline check (54 PASS, 0 FAIL, 6 BLOCKED, 2 NOT RUN), the unproven items and a per-criterion table (#2784).

The [2026-12-08 re-proof](./research/2026-12-08-issue-2783-demo-baseline-reset-live.md) adds a timeout fix and a per-criterion table. The [issue 2783 live proof](./research/2026-12-04-issue-2783-demo-baseline-reset-live.md) records the live dry run, two idempotent applies, the refusal checks, the idle-revision guard fix and a per-criterion table (#2783).

The [issue 2784 live proof](./research/2026-12-04-issue-2784-demo-check-live.md) records two live runs of `make demo-check` (one with `--with-model-call`), the real drift it reports, a per-criterion table and the gap-check fix for a document record with no stored bytes.

The [issue 2784 re-proof of 8 December](./research/2026-12-08-issue-2784-live.md) records a live `make demo-check` run, the `liability-unknown` AI hold that fails the home-page Awaab's Law answers, the checker fix that names the hold and a per-criterion table (#2784).
The [issue 2784 re-run of 8 December](./research/2026-12-08-issue-2784-demo-check-live.md) records two live runs on revision 646b8c2dd0, the load that made the staff API slow, the map timeout reclassified as BLOCKED and a per-criterion table.
The [issue 2784 r2 re-proof of 8 December](./research/2026-12-08-issue-2784-live-r2.md) records live runs on build d232683927 after the AI hold cleared, the gap-check retry and slow-map BLOCKED fixes in the checker and a per-criterion table (#2784).

The [issue 2736 notice wording note](./research/2026-12-05-issue-2736-notice-wording.md) records the round 7 judge failures and the fix that stops the withheld notice inventing a reason when nothing was retrieved.

The [issue 2896 chat reply wording note](./research/2026-12-05-issue-2896-chat-reply-wording.md) records the generic withheld wording, human routes and reference gap disclosure.

The [issue 2830 evidence note](./research/2026-12-04-issue-2830-gap-check-and-drift-evidence.md) records the live gap-check and ZF-2025-0031 drift evidence, the failing-then-passing checks and a per-criterion table (#2830).

The runbook Reset and check section (issue 2786) has its own
[evidence note](./research/issue-2786-live-2026-12-03.md): the live check, the
reset dry run and the owner decisions of 3 December.

The [evening rerun of 4 December](./research/issue-2786-live-2026-12-04-r2.md) records the live check on revision 0000346, the image-tag check fix in `tools/demo_preflight.py` and a per-criterion table (#2786).

The [issue 2741 briefing citations note](./research/2026-12-08-issue-2741-briefing-citations-live.md) records why the live briefing carried no checked citations, the marker-splitting fix and a per-criterion table (#2741).

The 2 December AI grounding update to the capstone pitch and demo adds the
[AI-forward runbook flow](../capstone/demo/runbook.md#ai-forward-flow-on-zf-2025-0031-2-december)
(law store questions, opening the cited document, the Decision 1.1 gap check,
the 21 of 30 Foundry evaluation and the gates the demo profile bypasses) and the
[runtime agent graph](../capstone/source/diagrams/agents/text-equivalent.md)
drawn on S13. Live proof of the grounding popup, reference citations and demo
gates is unproven until the demo image is released.

The [2 December capstone cost review](./research/capstone-deck-cost-review-2026-12-02.md)
recosts Azure for a 12 hour, 5 day uptime window (USD 465-1,421 a month, USD 335
persistent), gives per-home cost at 15,600 and 31,200 homes and lists the levers
to lower persistent cost with their trade-offs.

The [1 December CxO presentation review](../capstone/source/review-2026-12-01.md)
connects the original five responsibilities to permissioned channels,
specialists and task helpers. It separates rules, Decision 1.1 document
checks and generative drafting, records current nano/mini bindings, refreshes
the GitHub activity denominators and links the
[public arXiv preprint](https://arxiv.org/abs/2611.38898v1).
The main pitch includes the architecture; the 1 December demo plan ended with a
matched Foundry conversation and available usage, superseded by the 3 December
owned-action ending. Trace arrival was verified by
metadata queries, while fresh signed-in portal selection and rehearsal
remain unperformed.

The [Foundry trace-query repair](../../infra/README.md#foundry-trace-queries)
distinguishes the viewer's query permissions from the project identity's
ingestion role. The Owner's query failed because Application Insights public
queries were disabled; the approved query-only change resolved that error.
Bicep now declares the connection and publisher grant, with a default-off
development query exception recorded in the
[network posture](../architecture/network-posture.md#recorded-exercise-exceptions).
Private ingestion is unchanged; a successful zero-row query does not prove
new traces are being collected.
The separate `allowPublicFoundryAccess` demo setting now makes the Foundry
account reachable from a public browser while retaining Entra authentication.
The live account and authenticated agent-list endpoint were verified on
2026-11-30. The repaired collectors now store correlated HTTP, workflow and
model-call spans from one bounded synthetic assistant invocation, which ended
with two timeout attempts. The measured operation lacked project attribution.
Under D16, corrected collectors now tag the project and stable external-agent
IDs; all five ACA capabilities appear in Foundry's catalogue. A fresh bounded
operation has 18 stored spans, all project-tagged, two agent-ID matches and two
model spans. The actual Foundry agent detail view displays its trajectory and
matching metadata, including timeout errors; the task failed after two attempts.
[External registration and its limits](../../infra/monitoring-runbooks.md#foundry-attribution-and-external-catalogue)
explain why execution can remain on ACA. Trace visibility is verified, not
successful proposals, consumption, cost or full publication acceptance.
The Bicep collector route is now explicit through `enableAgentTelemetry`,
with per-workload managed identity and scoped publisher grants. Offline
configuration, image and policy checks do not establish live ingestion.
The [chat coverage and counter distinction](../../infra/monitoring-runbooks.md#foundry-attribution-and-external-catalogue)
records the separate Employee assistant tracing gap, including selected
specialists and rules answers after real model attempts. The app's SQL counter
reconstruction can be blocked while project-tagged Foundry spans are arriving.
The chat instrumentation now has project-tagged runtime/specialist spans and
conversation metadata. Current configuration also permits optional redacted
turn content, so absolute content-free descriptions are superseded. Source
and serving-model attribution are incomplete; missing usage is Unknown.
The [1 December reconciliation](../capstone/source/review-2026-12-01.md#demo-review-and-foundry-ending)
records metadata-only verification and the remaining portal/rehearsal gap.

The [30 November employee-led demo](../capstone/demo/runbook.md#checked-cases-and-readiness-2026-11-30)
records actual priority cases, the `How to prepare briefings and draft requests`
AI-versus-rules switch, programme progress, map-to-case navigation, missing
Design/Consent evidence, live Employee assistant routing between zero-call
decision rules and `azure-openai` generation, `#/ai-observability` plus Log
Analytics logs, sensor freshness, explicit resident AI choices and a signed-in
contractor's job view and server-side denials. On revision `0000233`, Employee
assistant and `Read with AI` HTTP 500s were resolved; the dated blockers included
`assistant_releases` task admission, SQL write-lock contention (`18,444 > 10,000`
`MAX_CHECKPOINT` blocking the 24-hour RAI counter table), `ZF_OTEL_ENDPOINT`
span export and the resident sensor-sharing save `503`. The
[1 December task pass](./research/issue-2600-live-postdeploy-2026-12-01.md),
[resident sharing pass](./research/issue-2601-live-2026-12-01.md) and
[counter recovery](./research/issue-2599-rai-metrics-24h-window-2026-12-01.md)
supersede the relevant failures: validated funding/document results,
saved/withdrawn sharing and counted rolling metrics now have dated evidence.
Priority validation still failed; the counter's 10,000-event limit remains.
The 1:50 panel cut and fifteen-minute pitch allocation are unchanged.
The [issue 2697 note](./research/issue-2697-live-2026-12-02.md) records the withheld
Employee assistant replies, their causes and the fix.
The [issue 2697 grounding note](./research/issue-2697-grounding-2026-12-02.md) records the
reference citations and receipt fields added to rules answers.
The [issue 2705 note](./research/issue-2705-live-2026-12-02.md) records the case Documents
tab changes: result placement, gap-check wording and official reference links.
The [issue 2738 note](./research/issue-2738-alerts-ai-notice-2026-12-02.md) records the
Regulatory alerts panel change: no plain-language checkbox or role notes, an AI-generated notice.
The [issue 2737 note](./research/issue-2737-chat-limits-2026-12-02.md) records why live
model calls were rejected and the raised chat limits for several sub-agents.
The [issue 2737 live latency note](./research/issue-2737-live-latency-2026-12-03.md) records the
live reply-time baseline, the 20 s start budget and the per-criterion proof table.
The [issue 2737 live r346 note](./research/2026-12-04-issue-2737-live-r346.md) records the reproduced
0122 multi-agent withhold, its local fix, a 20-question live thread and the per-criterion table.
The [issue 2713 note](./research/issue-2713-live-2026-12-02.md) records why conversation
CT-2c0189a6fa5a4fb4 had no `db.transaction` and why reference reads were silent, and the
`reference.read` spans added.
The [issue 2715 note](./research/issue-2715-foundry-monitor-2026-12-02.md) explains why the Foundry
Monitor looks empty or error-only for external agents and records the provider attribute fix.
The [issue 2708 note](./research/issue-2708-live-2026-12-02.md) records the
assessment-preparation chat 500s, the shared-connection fix, the per-agent-call
diagnostics and the telemetry gap list.
The [issue 2708 GenAI note](./research/issue-2708-genai-2026-12-02.md) confirms the gap-check,
briefing and `general` chat telemetry gaps live and records the model, token and provider fixes.
The [issue 2739 note](./research/issue-2739-general-trace-2026-12-02.md) explains why General chat
spans reached App Insights without agent identity (a span attribute limit of 16) and records the fix.

The [28 November privacy/residency/Responsible AI review](./regulatory/reviewed-updates/2026-11-28-privacy-residency-rai-review.md)
supports the main capstone story: not-for-profit stewardship, resident privacy,
a proposed UK Standard-model processing target and accountable human decisions.
Its [6 December owner-note follow-up](./regulatory/reviewed-updates/2026-11-28-privacy-residency-rai-review.md#owner-note-follow-up-6-december-2026)
answers the PowerPoint annotations on Microsoft 365 residency, UK Standard
catalog entries and automated decisions, with lifecycle conflicts and
unverified tenant/live evidence left explicit.
The [owner-note publication evidence](./research/reports/2026-12-06/capstone-owner-notes/rpi/)
retains the original research, annotated note text and generated-delivery checks.
The [architecture analysis](../architecture/environment-region-quota-strategy.md#privacy-and-accountable-human-review-2026-11-28)
keeps current Global/Sweden options, provider-location exceptions and optional
local sovereignty distinct. Real-data, legal and operational RAI acceptance
remain pending; the low Global nano rate is not a UK-resident quotation.

The [27 November demo-first presentation review](../capstone/source/review-2026-11-27.md)
indexes the retained RPI/GitHub history and investigates eight delivery
decisions and adverse outcomes. It distinguishes whole-corpus indexing from
individual reads, current source from dated live observations and measured
Tokenomics from unknown accepted-outcome cost. The
[speaker script](../capstone/pitch/speaker-script.md) embeds the complete
[demo runbook](../capstone/demo/runbook.md). The 3 December route starts the
demo at 03:10 and retains the fifteen-minute working allocation. The earlier
review corrects the completed-study and source-coded Quality
flag story without claiming live model acceptance or a performed rehearsal.

The paper's [final editorial pass](../capstone/thought-leadership/everything-but-the-software/README.md#final-editorial-pass-26-november)
shortens the article, moves audit history into the existing Supplement,
standardises the eight observed CR1 contrasts and moves the prediction-verdicts
table into Section 7. Its
[change log and numeric audit](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#final-arxiv-release-pass-26-november)
record the before/after metrics, every numeric difference and the verified
public status of both OSF registrations alongside owner-confirmed employer
clearance and coauthor approval. Earlier revision records below are historical.

The paper's [marked author-voice revision](../capstone/thought-leadership/everything-but-the-software/README.md#marked-author-voice-revision-26-november)
starts with eight owner annotations, then applies the learned reader-context
and narrative checks across all 71 headed sections. The
[revision record](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#marked-author-voice-revision-26-november)
tracks dispositions and validation. All 88 selected authoring tests pass;
a separate 75-page preview is source-bound and the delivered PDF is untouched.
Scientific results and original annotations are preserved.

The paper's [26 November unsupported-claim revision](../capstone/thought-leadership/everything-but-the-software/README.md#unsupported-claim-revision-26-november)
adds named-source and case-record anchors and cuts unsupported speed, cost
and causal assertions. The
[disposition table](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#unsupported-claim-revision-26-november)
records the narrower claims and evidence limits. All 88 selected authoring
checks pass; native-diagram regeneration remains unavailable. A separate
75-page preview matches the final sources. The owner-approved concurrent
delivered PDF is retained without claiming equivalence to those sources.

The paper's [25 November concrete-example revision](../capstone/thought-leadership/everything-but-the-software/README.md#concrete-example-revision-25-november)
reviews all 71 headed sections across eight active TeX sources. Generic
explanations now use retained sign-in, staff-binding, prototype-approval,
ranking and read-only-view examples. The
[evidence map](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#claim-to-example-and-evidence-map)
records source locators and verification limits. All 88 selected authoring
checks pass; diagram regeneration lacks its browser. The separate preview
has 75 pages, while the delivered PDF and scientific results remain unchanged.
Human and publication approvals are still separate.

The paper's [24 November publication revision](../capstone/thought-leadership/everything-but-the-software/README.md#publication-revision-24-november)
uses the completed exploratory study to resolve the
[24-item publication checklist](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#publication-checklist)
through reporting corrections, narrower claims and explicit deferrals.
It adds retained-history, CR1-prerequisite and held-billing tables, a bounded
historical coordinator recovery, a sanitized GitHub study deposit release, full-text
citation cleanup and a rebuilt 73-page PDF. The
[validation record](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#publication-validation-and-delivery)
records 74 of 75 authoring checks passing, the unresolved diagram-rendering
failure and pending human publication gates. No new experimental round ran.

The paper's [24 November scientific author-voice revision](../capstone/thought-leadership/everything-but-the-software/README.md#scientific-author-voice-revision-24-november)
reviews all 70 active sections against the completed experiment report and
the owner's blog samples. The revised abstract and narrative distinguish
stable retention from missing features and extension failures. Numerical
evidence, equations, prompts and source records are preserved. The
[revision record](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#scientific-author-voice-revision-24-november)
keeps validation and publication limits explicit; earlier entries below
retain their dated scope.

The owner-requested [IoT and resident architecture update](../capstone/source/diagrams/architecture/text-equivalent.md)
adds the home-sensor receiving chain, telemetry/history and average-service
responsibilities, and the separate resident site to both
[architecture views](../architecture/README.md) and the current capstone model.
The main presentation gains a full Azure deployment slide, including support
services and gated options, alongside the CxO summary. Read the
[current source guide](../capstone/source/README.md) for insertion-aware slide
mapping and the [communications review](../capstone/source/review-2026-11-08-cxo.md)
for evidence and remaining checks. Historical page references below retain
their original revision context. No diagram or slide activates real-home
monitoring, shared-case resident identity, autonomous safety decisions or a
new analytics platform.

The [8 November CxO/story review](../capstone/source/review-2026-11-08-cxo.md)
strengthens the main-route recommendation, deterministic workflow/AI distinction
and exact autonomy levels, while aligning appendix questions and preserving
native numbering, links, timing and cost evidence. The
[application and Azure diagram package](../capstone/source/diagrams/architecture/text-equivalent.md)
contains original editable CxO and full Bicep-grounded views with readable
projection, source/icon provenance and explicit integration/privacy/compliance
limits. Prepared materials do not establish live listening, composure,
production acceptance or a higher score.

The paper's [16 November source-only readability revision](../capstone/thought-leadership/everything-but-the-software/README.md#human-readability-source-revision-16-november)
clarifies the article and all active TeX inputs for computer scientists and
data scientists working with LLMs in the SDLC. Equations, tables, prompts and
citations are preserved. A separate 73-page PDF validates the source; the
existing PDF is excluded at the owner's request. Structural checks and
73 of 74 authoring tests pass; the browser diagram exporter remains
unavailable. The following delivery descriptions retain their dated scope.

The later [conservative prose follow-up](../capstone/thought-leadership/everything-but-the-software/README.md#conservative-prose-follow-up-16-november)
includes the owner's abstract edits and checks all seven active TeX inputs,
with only small further wording changes. It preserves earlier bindings and
the existing PDF. Structural checks and 73 of 74 tests pass; the unchanged
diagram exporter cannot import `esbuild`. No compiler is available on PATH,
so this follow-up has no fresh PDF or rendered-layout validation.

The approved [copy-review recommendations](../capstone/thought-leadership/everything-but-the-software/README.md#copy-review-recommendations-16-november)
narrow an unsupported absolute, distinguish historical reporting instructions,
clarify attribution and verification limits, and use descriptive result wording.
The source-only update retains earlier bindings and the existing PDF.
Structural checks and 73 of 74 tests pass; the unchanged diagram exporter
still lacks `esbuild`. Scientific and final approvals remain separate.

For the paper's [single-document delivery](../capstone/thought-leadership/everything-but-the-software/README.md#single-document-delivery),
the owner-selected title is preserved and the supplement is part of the
main PDF, with reconciled labels and one bibliography.
The current v22 coauthored delivery has 72 pages, with the additive Supplement
starting on page 45 and the source/digest register on pages 70-72. The
[15 November narrative and TODO revision](../capstone/thought-leadership/everything-but-the-software/README.md#narrative-learning-and-todo-reconciliation-15-november)
connects the interrupted workflow, hypotheses, unexpected findings and learning
for a separately designed future study. Detailed theory, assumed economics
and unapproved follow-up/resource candidates move into the existing Supplement.
The [remaining-work plan](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#remaining-work-in-dependency-order)
separates VM chronology and metadata, inference/source checks, deposit and
approval obligations. The supplied acknowledgement corrects clearance receipt
to 14 November; the expected 29 November response is not approval.
Structural checks and 72 of 73 tests pass; the browser diagram-export check
is unavailable. Existing table data, equations, prompts, figures, source values
and historical bindings are preserved. The preceding v21 70-page delivery
(Supplement page 48) remains in the binding and dated record. The
[15 November provenance and readability revision](../capstone/thought-leadership/everything-but-the-software/README.md#provenance-and-readability-15-november)
moves 61 unique identifiers out of prose, adds local arm/checkpoint/uncertainty
explanations and shortens repeated result and assistance histories. Its
then-current 72 authoring tests and structural checks passed with no page
growth. The preceding v20 70-page delivery (Supplement page 51)
remains in the binding and dated record. The
[15 November final-results and chart interpretation record](../capstone/thought-leadership/everything-but-the-software/README.md#final-results-and-chart-interpretation-15-november)
incorporates all 315 completed trajectories, sixteen execution sources, updated
contrasts and billing, and source-bound empirical charts with explicit
higher/lower, zero/interval, unknown-outcome and quality-matched cost cues.
The economics graphic remains an assumed model, and the hybrid policy remains
an untested follow-up. The
[14 November critique and falsifiability revision](../capstone/thought-leadership/everything-but-the-software/README.md#critique-and-falsifiability-revision-14-november)
separates the short-horizon decay premise (P1) from the consolidation remedy
(P2 10-point coverage threshold and P3 CR1/cost payback) and the structural
manipulation check (`tab:predictionverdicts`), surfaces the per-model
coverage split in the abstract, main results and conclusion, and specifies a
30-to-40-cycle brownfield factorial follow-up experiment (`sec:futureexperiment`).
The [14 November finalization follow-up](../capstone/thought-leadership/everything-but-the-software/README.md#finalization-follow-up-14-november)
records the exact Coach assessment, original-source qualifications, scoped
participant-name review, retained timing/version metadata and the selected
experiment GitHub deposit. Manager approval and the earlier CELA submission
are owner-reported; final-version clearance remains unconfirmed. The
[14 November report refresh](../capstone/thought-leadership/everything-but-the-software/README.md#attested-report-refresh-14-november)
adds owner-attested coverage of 313 completed trajectories, exploratory
complete-pair intervals, allocation bounds and observed-scenario judge
contrasts with abstention counts. It preserves the
[14 November readability revision](../capstone/thought-leadership/everything-but-the-software/README.md#readability-and-interpretation-14-november)
and its findings-led structure, split tables, corrected structural-target
interpretation and detailed Supplement. The completed
315-trajectory five-arm S1 results and retained judging/calibration/SDK records
are now grounded in
[final experiment report](https://github.com/jmservera/ama-thought-mve/blob/d097a10b090baefadf995ecd910eb96c324f0234/results/EXPERIMENT_RESULTS.md)
(`jmservera/ama-thought-mve` commit `d097a10b`), following the original
[13 November study results update](../capstone/thought-leadership/everything-but-the-software/README.md#study-results-and-post-collection-judging-13-november).
The completed owner-attested frame unlocks the automated whole-study primary
(`primary_estimates_available = true`) and all four coverage contrasts.
Two CR1 outcomes and 55 billing holds remain unresolved. Judging retains the
earlier 313/315 snapshot with 626 evaluable packets and 1,252 calls; it was
not silently completed when the development runs completed. Scenario
abstentions, scheduling dependence and unregistered amendments remain explicit.
The v19 66-page delivery (Supplement page 47) and v16 60-page readability delivery (Supplement
page 44), v15 56-page results delivery (Supplement page 46) and earlier v14
49-page pre-results delivery (Supplement page 39) remain in the revision record.

The later [8 November study update](../capstone/source/review-2026-11-08.md#later-8-november-study-and-coauthor-update)
records owner-confirmed OSF base `xcpt4` (7 November; public API returned 401),
an ongoing **unregistered exploratory amendment** and coauthor
Isabel Cabezas Martin's separate execution/data-collection role. Both
authors work at Microsoft; this is not independent institutional validation.
Active source `e71037d9`, selected 21/default 12, three models/five arms,
F1-F10 plus CR1 and seed 2027 are distinguished from older plans.
The reported 651/227/369 steps under three implementations total 1,247;
they are not independent replicates, one frozen source or reported efficacy.
The [paper's current record](../capstone/thought-leadership/everything-but-the-software/README.md)
and pages 22/40 supersede paused/prospective-only status, not earlier adverse
reviews or unresolved interpretation/approval limits.

The [8 November measurement clarification](../capstone/thought-leadership/everything-but-the-software/README.md#measurement-provenance-8-november)
adds an outcome/proxy/resource table, actual raw field/instrument definitions
and source-bound active B/C templates. At that running-source pin there is no separate numerical AI
outcome judge: model review is a treatment, while hidden contracts and fixed
analysis tools measure outcomes and structural proxies. Current-source
inspection confirms conservative loss/composite CR1 summaries and the Ruff
inline-`noqa` limitation; no running instrumentation or data is changed.
The v13 single PDF has 45 pages, Supplement 37, with 50 authoring checks
and PDF bounds/destinations verified. Historical/adverse records, coauthors,
registered-base/unregistered-amendment disclosure and result TODOs remain;
independent/human and publication approvals are separate.

The [9 November supplementary judging revision](../capstone/thought-leadership/everything-but-the-software/README.md#supplementary-blind-judging-9-november)
adds a separate prospective, exploratory post-collection workflow assessment
at source `b7973e20`. Archived eligible checkpoints supply witnessed endpoint
loss; anonymised evidence supplies four separate ordinal API-task ratings.
Full allocated-frame missingness, nested rating units, treatment-dependent
acquisition, residual blinding, human calibration and separate paid-judging
authorisation remain explicit. The running experiment, original endpoints
and deferred results are unchanged; source inspection and a Coach-guided
assisted assessment do not establish collected ratings or scientific approval.
The owner's technical-flow continuation also separates host Python/
JavaScript transport, tool-enabled development in fresh containers and
read-only post-run replay followed by evidence-only judging. A paired
conceptual runtime figure describes those source contracts without
claiming every historical runtime was newly verified.

The owner-requested additive revision removes repeated Background, figures
and case narratives; the paper retains only extra source
qualifications and methodological/provenance detail in its Supplement.
The [nine-point author review](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#author-review-disposition-1-november)
restores the discovery-to-backlog-to-feedback account, abstracts the case and
records the supplied project export. Four requested scientific skills support
the equation audit; risk/annotation domains and discrete break-even are
explicit. Scheduling-block dependence remains an interpretation/approval
issue; reported exploratory collection does not establish its resolution.
The [2 November allocation revision](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#prospective-allocation-revision-2-november)
retains three models and five proposed arms, with 12 (default), 21 or 33
independent repository trajectories per model per arm: 180/315/495 study
trajectories. The researcher records the choice and rationale before study
collection; saved selection is immutable on resume and outcome-driven
resizing is prohibited. The ten-point B-D normal planning minima correspond
to assumed SDs of 15/20/25 points, not measured variances or interchangeable
80%-power guarantees; default 12 is not an 80%-power design at SD 25.
Combined nominal allowances of 1,107,000/1,876,500/2,902,500 credits do not
enlarge the actual 300,000 aggregate envelope or 270,000 admission ceiling.
Prior spend, unknown-usage holds and full-allocation affordability remain
gates. The [5 November recovery and scientific review](../capstone/thought-leadership/everything-but-the-software/anc/revision-report.md#recovery-and-scientific-alignment-5-november)
verified current public MVE source `5ab24be4`, published v6 execution source
`7de2f0d4`, all five arms and the immutable selector, superseding the earlier
A/B/C-only assessment from stale local snapshots. Observed-subset retention
bounds and graded/prerequisite CR1 reports remain prospective reporting
requirements not established in the inspected analyzer/export.
Independent-arm resampling is implemented, but scheduling-block inference
and the primary availability rule still need an explicit source-bound
scientific decision for accepted inference. The historical v6 manifest records no prospective
OSF completion or collection authorization; release existence is not approval.
The original review, historical v4 assets and dated inspections are retained.
Three pinned static snapshots, source/access limits, lexical validation and
corrected zero/undefined and break-even figures are retained. Source metadata
and code tests do not establish scientific acceptance or historical deployed
usability. Public development PRs are owner-authorized; future privacy,
approved source alignment, proper prospective OSF amendment, affordability and
scientific acceptance remain unproved; the reported running amendment is
exploratory, not evidence that those earlier gates were met. Historical cloud
exports are explicitly deferred.
Original v4 assets, adverse critiques and prior data remain unchanged.
The [new reflection/memory source check](../capstone/thought-leadership/everything-but-the-software/anc/supplementary-context.md#reflection-memory-and-self-improvement-1-november-source-check)
distinguishes Ng's human-feedback opening from Moroney's later reflection/
technical-debt examples and the separate Anthropic-presented memory talk.
Uploader headlines/percentages are not findings. Ng recommends Self-Refine,
Reflexion and CRITIC but is not their coauthor; MedAgentBench is his
verified coauthored interactive-evaluation paper. Source-limited integration
changes neither the experiment nor registration. The owner confirmed focused
documentation checks and topic-only publication in PR #692.
The [PR review corrections](../capstone/thought-leadership/everything-but-the-software/README.md#pr-review-corrections)
cover the five initial inline findings: complete figure integration, exclusive
evidence writes, comment-aware TeX input handling and two broken protocol
sentences. Twenty-seven focused authoring tests and the affected builds pass;
the experiment, title and approval boundaries are unchanged. The later Ruff
denominator correction uses only submitted Python lines, with regenerated
evidence and original figures retained as superseded. Thirty-two focused
authoring regressions cover the earlier corrections and unified delivery.
The [Tectonic warning remedy](../capstone/thought-leadership/everything-but-the-software/README.md#tectonic-warning-review-and-remedy)
uses a literal wrapped renderer without the old Latin-1 `lineno` dependency,
with scoped citation alignment and no diagnostic suppression. Thirty-four
focused tests cover the original additive revision and unchanged prompt.
The recovered, source-aligned candidate adds ten regressions; all 44 pass.
Its rebuilt 38-page PDF retains the Supplement on page 33, with checked
text bounds/internal links and one inherited `inputenc` compatibility warning.

For the [31 October live app observations](../architecture/cutover-evidence-pack.md#live-app-verification-2026-10-31-refs-523-524-570-432),
resident sign-in and chat open/close, resize, dock/undock and narrow/wide
containment passed; five actually loaded resident assets match source pin
`45121932`. Employee health passed, but independent directory attestation was
denied: zero employee sign-ins, with chat/map/case, tabs/assets, capacity and
metering blocked. #523/#524's explicitly permitted pending-record rows are
ticked, not successful live acceptance; both remain open. #570/#432 remain
unproven, with no new ticks. No Azure configuration/deployment or AI/booking/
consent changes occurred, and no new deployed defect was demonstrated.
The later full local gate failed on a too-long persistent Chromium socket
pathname, blocking SQL; [#608](https://github.com/jmservera/ama/issues/608)
records this separate local-tooling bug. Partial group passes do not authorize
publication or establish live employee acceptance.

For the [2 November live employee acceptance](../architecture/cutover-evidence-pack.md#live-employee-acceptance-2026-11-02-refs-570),
the test account signed in once against an object ID obtained independently
from the Entra token endpoint, and strict admission, chat, map filters, case
view and Today's briefing all passed (chat reply was workflow-only, so no live
AI claim). This proves #570 criterion 3; #523, #524 and #432 are unchanged.

For #432, the [dated Tokenomics engineering/gap matrix](./resources/ai-tokenomics.md#source-only-metering-extension-2026-10-31-refs-432)
and [official price-source metadata](./resources/azure-ai-price-source-2026-10-31.json)
record the existing-ledger extension, request/financial admission and billing-led
accepted-output reporting. Applicable prices, actual Azure reconciliation,
OD-51, complete resident/historical joins and an authorised held-out batch
remain missing. The [pitch drafting insert](./resources/ai-tokenomics.md#pitch-drafting-insert-2026-10-31)
carries the source-only result and stated gap for the current authoring route,
not changed/generated slide notes, a question bank or a rehearsed deck.
PR #602's 31 October source corrections retain shared document-call limits
and store-independent report validation; human rejection persists despite
missing/held financial joins, which remain visibly incomplete and Unknown.
The final three-thread correction retains bounded model mismatches for
non-retryable quarantine/release suspension, preserves reports during backend
meter holds, and returns consistent saved/manual responses at the exact
9,999-to-10,001 event boundary without redispatch.
Hosted follow-up also preserves terminal revocation and capacity-held assistant
completion without rolling back mismatch quarantine or financial settlement.

For #570, the [employee acceptance adapter](../../src/api/README.md#employee-acceptance-identity-check-570)
uses immutable expected identity and fresh navigation/action admission, with
correlated actual map rendering rather than HTTP/selection-only acceptance.
Cluster containment allows only 1e-9 degrees of centroid roundoff; points and
geographic limits stay exact. Source CI enforces all three maintained Chromium
regressions after browser installation, retaining qualified early discovery.
Local constructed Chromium evidence is not live Aadi chat/map/case acceptance;
independent expected-object attestation remains unavailable.
The [local browser gate](../../src/README.md#local-rpi-gate) also requires the
post-install employee CLI without extra selectors, with pinned test import paths
and three-test, zero-skip evidence in both execution and receipt verification.

For capstone work, start with the [current working set](../capstone/README.md),
[complete native/JSON source guide](../capstone/source/README.md),
[pitch preparation](../capstone/pitch/README.md) and
[demo runbook](../capstone/demo/runbook.md), whose
[21 November timed script](../capstone/demo/runbook.md#complete-the-prepared-flow)
covers AI evidence, Azure observability, sensors, employee work, the lifecycle
and resident self-service. Its complete panel route is 1:50; the optional
ten-minute allocation includes eight minutes of prepared navigation and two
for questions or recovery. The rubric asks for an under-two-minute demo;
the longer slot remains a repository plan to confirm with the panel.
Conversation-to-Azure correlation, a monitoring button, live model releases
and measured savings are not established by the script. It retains the
[owner-selected five-home demo target](../capstone/demo/runbook.md#demo-operating-mode-and-five-homes-owner-selected-target-2026-11-12)
(Refs #134, #184): five replay-selected synthetic case ids with direct Workbench links, now labelled a superseded
historical target, with the [live demo status](../capstone/demo/runbook.md#live-demo-status-2026-11-21) (20 homes, 5 minute cadence)
beside it. See the [issue 2203 live evidence note](./research/issue-2203-runbook-live-2026-11-21.md). The
For #2189, the [Source CI critical path evidence](./research/ci-critical-path-2189.md) records hosted timings (src-api 22 to 28 min) and per-criterion status.
[8 November autonomy and product-story review](../capstone/source/review-2026-11-08.md)
corrects the original-versus-built framing, maps exact L2-L4 requests to
current preparation, distinguishes historical Decision 1 from current
generation, explains optional resident access and traces design-thinking
decisions. Its complete Project 7 snapshot is dated and must be refreshed
before final delivery; board Done includes not-planned work.
The 2026-10-29 reorganization retained the native baseline and all 36 media
inputs. The owner retired the obsolete history folder on 2026-12-04 after
verifying recovery of its 63 files. The
[retirement receipt](./resources/capstone-history-retirement-2026-12-04.json)
preserves their exact identities and the prior 15-export archive accounting.
The [owner-corrected product-first story](../capstone/source/review-2026-10-30.md#current-revision-product-first-future-later)
explains discovery on page 8, shows the [DT Coach's editable resident journey](../capstone/source/diagrams/discovery-journey/text-equivalent.md)
on page 13, and establishes the current product/adoption on pages 14-15.
Fabric and Power BI are not current components: only closing pages 23-24
propose future portfolio history and semantic/preview ontology agent context.
Original media and editable diagram sources are retained; the broader proposal
crosswalk remains reference depth, not the current-product architecture.
The [illustrated visual refresh](../capstone/source/review-2026-10-30.md#illustrated-visual-refresh-on-linux)
restores page 3's timeline, improves page 13's native-exported resident map
and adds page 39's editable pain/gain value canvas. The explicit Linux preview
preserves 108 PDF slide jumps; it does not replace native PowerPoint or human
acceptance. The additional index hit-region fix leaves 40 untouched slide
renders unchanged in the same renderer, with no overlapping PDF destinations.
Page 16 and the appendices retain deeper comparisons. Native links remain
fixed jumps, not dynamic caller return.
No fresh rubric score, rehearsal, deployment or business benefit is inferred.

The [31 October source-binding and guard check](../capstone/source/review-2026-10-30.md#source-binding-and-guard-compatibility-2026-10-31)
re-verifies the unchanged delivered PPTX against LF authoring inputs and tests
NaN/infinity refusal in all four native-shape guards. Windows PowerShell 5.1
execution remains unperformed; local recovery is not hosted publication.
The source guide now defines CRLF/lone-CR-to-LF normalization for its four
textual source hashes, preserving BOM/whitespace and exact binary hashes;
source-hash regressions distinguish semantics from post-verification receipt binding.

For Refs #360, the
[transport integration qualification](../architecture/cutover-evidence-pack.md#transport-integration-qualification-2026-10-30-refs-360)
retains main's `src/` retirement and current infrastructure alongside DN1-DN5
and the offline private Blob implementation. The linked rubric diagnosis
distinguishes invalid D1 model output from a numerical regression; it claims
neither a fresh score nor live transport acceptance. The
[2026-10-30 review corrections](../../infra/README.md#review-corrections-2026-10-30)
bound download allocation and every serialized page and correct the active
Blob runbook without rewriting historical tag receipts. Prior exact-head
receipts remain historical; fresh local and hosted evidence is separate.

The [SQL latency diagnosis and sensor witness migration](../../src/core/README.md#sensor-witness-lookup-latency-and-migration-2026-11-30)
records the 8.249-second empty JSON lookup, roughly 296,000 delivery rows,
receiver-correlated SQL CPU pressure and shared-lock effects. Owner-authorized
rollout to `ca-cutover-test-demo-api--0000267` and `job-live-receiver` plus
live updatable-ledger migration cut the live witness miss to 0.0088-0.0386
seconds and receiver-window SQL CPU from 83.75-89.5% to 4.0-9.75%. Table/Blob
separation remains deferred.

For #185, the proposed (pending owner confirmation) [simulated-device credential lifecycle](./research/iot-sensor-analytics-research-plan.md)
decision records individual enrolment with one X.509 identity per simulated home,
Key Vault references only, and owner-run rotation and teardown. Implementation is
fake-only; live Azure and owner gates remain unmet.

For #190, the [current sensor validation and child dispositions](./research/iot-sensor-analytics-research-plan.md#current-validation-and-child-dispositions-2026-10-30-refs-190)
record annual offline backfill/replay checks, unchanged isolated scenario
results and the corrected both-stage dictionary. Per-check engineering evidence
is not composed-climate/live acceptance, downstream #111/#133 test use or an
owner-accepted deferral of open children.

Publication blocker [#572](https://github.com/jmservera/ama/issues/572) has a
[source candidate and focused evidence](../capstone/source/review-2026-10-30.md#publication-gate-unblock-for-572):
exact chat-panel discovery matching is paired with enforced Chromium execution
in the local gate and API CI. Focused checks and the actual browser case pass;
complete exact-head validation and independent assessment remain required.
The original failed receipt is not relabelled as successful.

The [Microsoft Fabric fit assessment](./research/microsoft-fabric-fit-assessment.md)
preserves the 2026-10-29 component assessment, scoped evidence corrections on
2026-10-30 and a separately labelled
[30 October future-context follow-up](./research/microsoft-fabric-fit-assessment.md#future-agent-context-option-2026-10-30).
Official documentation identifies ontology as preview; semantic relationships
could support permitted agent context, but no integration or quality gain is
demonstrated. The recommendation retains API/core/Azure SQL and defers
mandatory dedicated Fabric, while preserving a conditional read-only analytics
option for explicit portfolio/history needs. Ledger, permission/history,
private connectivity and CU/licensing are qualified. The 27 October overall
USD700 renewal through 2026-12-31 is distinct from unknown remaining headroom
and unestablished Fabric purchase permission; the source-cost comparison
includes potential loss of serverless idle-pause savings and post-trial
restoration verification. Source/contrarian research is not live validation or
adoption approval.

For #530, the [employee chat design and API guide](../../src/api/README.md#employee-chat-with-bounded-skills-530)
records one read-only chat agent, five repository-defined advisory skills,
explicit selection, role-projected grounding, minimal audit and workflow-only
fallback. Local browser/axe checks are not live employee-site, actual model,
screen-reader, voice-control or operational acceptance.

Evidence: the [whole-project Responsible AI review](./research/rai/project-rai-review.md)
assesses the 2026-10-28 source baseline across both sites, five bounded agents,
chat, briefing, IoT, data and infrastructure against NIST AI RMF 1.0. It links
the dated six-phase planner artifacts, labels evidence/hypotheses/unknowns and
proposes a backlog without creating issues. Operational approval, legal
currentness, fairness, meaningful human oversight and direct accessibility
acceptance remain unestablished; earlier RAI findings are not silently closed.

For #531, the [dated HAX design note](./research/ux/briefing-hax-design-note.md)
maps the HAX guidelines to the briefing and loading feedback, and the [design-system state inventory](./research/ux/design-system.md)
and [API loading/briefing guide](../../src/api/README.md#loading-feedback-and-todays-briefing-531)
record shared async feedback and the HAX briefing interaction: actual declared
sources and preparation time, explicit AI/rules labels, conditional draft
review and reversible local dismissal. These native Fluent-derived patterns
do not establish full Fluent adoption, staff usability, screen-reader/voice
acceptance or live employee-site cold-start verification.
The 2026-10-31 local correction executed successful draft reviews and
loading/recovery browser scenarios with zero violations in four pinned-axe
scans; three incomplete contrast checks remain human-assessment work.
The specialist note and live verification remain unmet, not issue closure.

For #110/#184, the [bounded streaming engineering and child dispositions](./research/iot-sensor-analytics-research-plan.md#bounded-streaming-engineering-2026-10-27-refs-110-184)
describe opt-in API SDK adapters, synthetic-only seeded replay, exact device
bindings, retained-history/SQL recovery and finite cost/rate/time controls.
Local fake-network/actual-constructed-SQLite evidence is not actual Hub,
credential lifecycle, Azure SQL handover, active budget alerts or whole AC-066.

For #79, the [live ranking publication evidence](./research/issue-79-live-ranking-publication-evidence-2026-11-18.md)
records a 2026-11-18 demo run on live Azure: the unsigned policy refused, a scheduled
job firing and create-only Blob publication. The named owner signature and Blob
immutability stay unproven.
A second run, [live ranking proof with retained evidence](./research/issue-79-live-ranking-2026-11-18.md),
keeps the raw outputs; it repeats the proof of the two ticked criteria and leaves the
owner signature, schedule and retention unproven.
For #2138, the [live comparison of the two remaining ranking criteria](./research/issue-2138-live-2026-11-23.md)
records that live still serves the unsigned draft policy, no ranking job is deployed and the
deployed orchestrator image lacks the publish module. Both criteria stay open.
For #76, the [live task queue evidence](./research/issue-76-live-task-queue-evidence-2026-11-18.md)
records the hazard clock and named owner on the live demo case card. The clock reads
unknown because the record has no timestamp, and no demo case has a safeguarding item.
The [second pass](./research/issue-76-live-r2-2026-11-18.md) adds masked screenshots and the
visible queue definitions; the criterion stays partly proven.
The [third pass](./research/issue-76-live-r3-2026-11-18.md) re-probes read-only: still 0 of 16
cases carry a safeguarding item, so that half stays unproven without writing demo data.
The [fourth pass](./research/issue-76-live-r4-2026-11-19.md) finds a safeguarding clock and
named owner live on `ZF-2025-0148`; the hazard clock still reads Unknown for lack of timestamps.
The [fifth pass](./research/issue-76-live-r5-2026-11-19.md) re-runs 35 targeted tests and confirms
revision 33 is still active; no source gap remains.
The [fifth pass](./research/issue-76-live-r5-2026-11-19.md) re-runs 33 local tests and confirms the
only gap is a demo-data decision (hazard awareness time); no source change.
The [sixth pass](./research/issue-76-live-r6-2026-11-19.md) re-runs the same 33 tests; the gap is unchanged
and needs an owner data decision; no source change.
The [seventh pass](./research/issue-76-live-r7-2026-11-22.md) wires the target clock and named owner into queue and
case-card clocks; proven locally, not yet deployed.
For epic #73, the [criterion audit](./research/issue-73-epic-live-2026-11-19.md) tabulates every
unticked criterion and adds a local HTTP test for the #76 clocks on list rows.
The [second-pass child disposition audit](./research/issue-73-epic-audit-live-r2-2026-11-19.md)
records one disposition per child (six closed, three open) and the residual of each open child;
criteria 1 to 3 stay unticked.
The [requirement trace](./research/issue-73-requirement-trace-2026-11-20.md) maps each requirement in the
issue to a repository test or a deferral, with an offline drift test; criterion 3 stays unticked.
For #96, the [live form schema approval evidence](./research/issue-96-live-form-schema-approval-evidence-2026-11-18.md)
records that the demo holds no registered schema and no shipped path records
an approval, so the approved-schema criterion stays unproven.
The [third run](./research/issue-96-live-r3-reverification-2026-11-18.md) repeats the
read-only probe and keeps the raw test and search output; the criterion stays unproven.
For #80, the [staged transition thresholds evidence](./research/issue-80-live-transition-thresholds-evidence-2026-11-18.md)
records that the one unticked criterion, owner-set thresholds, is a human decision and
cannot be proven for the demo; 125 importer tests passed.
For #221, the [restart authority and drill evidence](./research/issue-221-restart-authority-and-drill-evidence-2026-11-18.md)
records repository test proof of the RULE-024 and NFR-014 criteria on
2026-11-18; no live drill was run.

For #188, the [live Azure backfill and live series evidence](./research/issue-188-live-backfill-evidence-2026-11-18.md)
records a 2026-11-18 demo run on live Azure SQL through the IoT Hub and Event Hub
with demo SAS devices: joint per-home queries, handover seam and idempotent
re-run. The production X.509 receiver and indoor schema stay unproven.
For #185, the [live device identity evidence](./research/issue-185-live-device-identity-evidence-2026-11-18.md)
records a 2026-11-18 demo run: Hub-generated symmetric device keys issued, used for sending
and this run's identities removed (run 3 adds the home-to-device mapping). Durable secret storage and X.509 stay unproven; a [fourth audit](./research/issue-185-live-r4-audit-2026-11-18.md)
re-ran the repository tests and read the hub at zero devices; a [fifth re-verification](./research/issue-185-live-r5-reverification-2026-11-18.md)
repeats the hub read, log and repository scans and tests without creating identities.
A [sixth note](./research/issue-185-live-r6-sas-adapter-2026-11-18.md) records Hub-generated SAS enrolment added to the registry adapter, covered by simulator tests only.
For #2128 (the remaining #185 criteria), a [2026-11-23 note](./research/issue-2128-live-credential-storage-2026-11-23.md) adds an opt-in Key Vault durable store to the provisioning command, a clean 24-hour live log scan and a throwaway-hub teardown with a restarted store; a real Key Vault write stays unproven.
For #110, the [live IoT identity evidence](./research/issue-110-live-iot-identity-evidence-2026-11-18.md)
records a 2026-11-18 demo run: three distinct Hub identities sent schema-versioned readings with
stable IDs, read back from Event Hub; production X.509 receiver stays unproven.
A second run, the [live IoT Hub to SQL rerun](./research/issue-110-live2-iot-sql-evidence-2026-11-18.md),
sent 6 readings from 3 devices, all 6 stored in Azure SQL, with cleanup read back.
For #220, the [live challenge route evidence](./research/issue-220-live-challenge-route-evidence-2026-11-18.md)
records a 2026-11-18 demo run: guarantees, assurance flags and forbidden-field refusals observed
live, and a blocking defect that refuses every Entra-signed-in staff write to the route.
Outstanding #185/#187/#188/#189 live criteria and OD-43 remain explicit.
The [fourth run](./research/issue-220-live-r4-challenge-route-2026-11-18.md) finds the same image and 403 on revision 0000032; the open criterion stays unproven live.
The [sixth run](./research/issue-220-live-r6-criterion-5-2026-11-19.md) re-runs the 30 offline tests and finds the live image unchanged; the open criterion stays unproven live.

The [seventh run](./research/issue-220-live-r7-stop-2026-11-19.md) repeats the check: 30 offline tests pass, the live image is unchanged and no buildable gap remains.

The [eighth run](./research/issue-220-live-r8-oid-less-roster-2026-11-21.md) finds the 403 persists on revision 0000040 because roster rows without an oid are refused, and fixes the comparison locally; live success stays unproven until redeploy.

The [ninth run](./research/issue-220-live-r9-live-success-2026-11-22.md) shows the staff-recorded and digital routes succeeding live on revision 0000053 with protected state unchanged; retaliation over time stays production-only.

The [tenth run](./research/issue-220-live-r10-revision-0054-2026-11-22.md) repeats the probe unchanged on revision 0000054 and gets the same results.
The [eleventh run](./research/issue-220-live-r11-revision-0054-2026-11-23.md) repeats it on 2026-11-23 on revisions 0000054 and 0000026 with the same results and a per-criterion table.
The [twelfth run](./research/issue-220-live-r12-key-normalisation-2026-11-23.md) fixes a key-variant bypass in the non-retaliation guard, with a regression test.
The [thirteenth run](./research/issue-220-live-r13-key-variants-live-2026-11-23.md) shows the live API on revision 0000058 already rejects those key variants through its permitted-field list.

The [epic 218 selection note](./research/issue-218-first-unmet-demo-criterion-2026-11-19.md) adds an offline regression test for the signed-in staff principal and a per-criterion table for the epic.
For #130, the [live nomination route evidence](./research/issue-130-live-nomination-route-evidence-2026-11-18.md)
records a 2026-11-18 demo run: route panels and permissions read live, representative options absent
without confirmed authority, writes refused by the same identity defect, and the unticked
representative-participation criterion stated as unprovable for the demo.
For #129, the [learning-test bundle evidence](./research/issue-129-live-learning-test-evidence-2026-11-18.md)
records a 2026-11-18 local run of 32 existing tests with raw output retained: bundles and scope exclusions
proven for constructed cases only, atlas-owner mapping confirmation unproven.
The [second pass](./research/issue-129-live-r2-2026-11-18.md) reruns the suites and adds a signed-in
Playwright probe of the demo showing no discoverable bundle screen or route; the atlas-owner item stays unproven.
The [third pass](./research/issue-129-live-r3-2026-11-18.md) adds a stdin report CLI refusal check and a probe of revision 0000032; the atlas-owner item stays unproven.
The [second run](./research/issue-130-live-r2-nomination-route-evidence-2026-11-18.md) retains raw output,
confirms the same image and 403 defect, and keeps the criterion unproven.
The [third audit](./research/issue-130-live-r3-nomination-route-audit-2026-11-18.md) repeats the probe on the
unchanged image, adds 105 offline tests and a per-criterion table, and separates production-only items.
The [fourth audit](./research/issue-130-live-r4-nomination-route-audit-2026-11-18.md) sees a new revision on the
same image digest, the same 403 write refusal, and explains the form-encoded 400 as a JSON-only API.
The [fifth audit](./research/issue-130-live-r5-nomination-route-audit-2026-11-18.md) finds the same revision, image and 403, and adds a resident-app route check.
The [sixth audit](./research/issue-130-live-r6-nomination-route-audit-2026-11-19.md) records newer revisions on the same API image digest and a fresh offline run; the representative-evidence criterion stays unproven.
The [identity 403 fix note](./research/issue-130-identity-403-live-2026-11-18.md) explains the cause of that 403 (whole-dict actor comparison), the key-based fix, its regression tests and the unproven representative-evidence criterion.
For #124, the [Phase 0 discovery evidence](./research/issue-124-phase0-discovery-evidence-2026-11-18.md)
records a 2026-11-18 offline and synthetic-data run: nomination, endpoint, dictionary and two-sided
constraint rules proven in code, and the three unticked criteria stated as needing sponsor, owner
workshops and an approved company extract. The [second live pass](./research/issue-124-live-r2-phase0-discovery-audit-2026-11-18.md)
re-runs the tests and probe, finds no consumer or deployed surface for the discovery modules, and
restates the owner-only items without ticking any criterion. The
[third live pass](./research/issue-124-live-r3-phase0-discovery-audit-2026-11-19.md) repeats the checks
against newer demo revisions with the same result.
For #125, the [live discovery assistant evidence](./research/issue-125-live-discovery-assistant-evidence-2026-11-18.md)
records a 2026-11-18 demo run: no assistant route on the live API, deny-by-default boundary output,
and all three criteria left open with the reason each cannot be fully proven for the demo.
A [second run](./research/issue-125-live-r2-discovery-assistant-2026-11-18.md) repeats the probes and shows
that the one failing test passes in a clean installed environment (47 of 47); all three criteria stay open.
A [third run](./research/issue-125-live-r3-discovery-assistant-2026-11-19.md) on main `e3494f476` repeats the result (47 of 47, same live image) and records why no source change is warranted.
A [fourth run](./research/issue-125-live-r4-discovery-assistant-2026-11-19.md) on main `1dddac2e0` gives the same result (47 of 47, same live image).

For #184, the [live simulator stream evidence](./research/issue-184-live-simulator-stream-evidence-2026-11-18.md)
records the child-story status on 2026-11-18: #185 and #189 are still open, the demo hub has
a budget alert, and the live owner and time limit cannot be shown on the demo API.

For #184, the [run 2 live stream evidence](./research/issue-184-live-simulator-stream-run2-evidence-2026-11-18.md)
runs the repository simulator loop with Hub-generated symmetric keys on the demo hub, reads all 9 messages
back from Event Hub and retains the raw job output; the child-closure criterion stays unproven.

A [fourth run](./research/issue-184-live-r4-2026-11-18.md) retains sanitised outputs, finds the demo hub budget
alert (USD 25, 80 and 100 percent) and a per-criterion table; #185 and #189 stay open and nothing is ticked.

A [fifth run](./research/issue-184-live-r5-2026-11-18.md) re-reads child states, hub budgets and the 135 simulator tests;
the child-closure criterion stays unproven and nothing is ticked.

A [live demo run](./research/issue-184-live-demo-sim-consent-mix-2026-11-20.md) starts the simulator and receiver jobs on the demo hub, applies a 10 granted and 10 declined consent mix through repository code, and shows a Recent reading and Readings withheld in the staff app.

A [demo coverage note](./research/issue-2191-demo-sim-coverage-2026-11-21.md) records the code change for the simulator to cover at least half of all homes with a configurable skip rate, with local test evidence and the live items not proven. A [live coverage note](./research/issue-2191-live-coverage-2026-11-21.md) adds the live readbacks: 443 homes, a 20 home cohort and the skip rate proven in the deployed image. A [live cohort note](./research/issue-2191-live-cohort-222-2026-11-21.md) records the live cohort of 222 of 443 homes with a 111 and 111 consent mix and a 10 percent skip rate, and the control cap defect found on the way. A [live readings note](./research/issue-2191-live-readings-2026-11-22.md) diagnoses why only 24.9 percent of homes had a fresh stored reading (declined homes are never stored, receiver write throughput), records a 288 home cohort with 261 granted, a receiver lookback setting and live coverage samples (peaks 51.7 to 56.7 percent, mean 39.9 percent), and leaves the steady half-of-homes criterion unproven. A [live SQL capacity note](./research/issue-2191-live-sql-capacity-2026-11-22.md) finds the 10 DTU Standard S0 database at its DTU limit despite receiver batching, records the `az` scale to S3 and a 30 minute sample series (mean 56.4 percent of 443 homes fresh). A [coverage re-proof note](./research/issue-2191-live-coverage-reproof-2026-11-22.md) repeats the sample series after the change (15 of 15 samples at 51.5 to 58.5 percent, mean 56.3 percent of 443 homes fresh, 18:35 to 19:03 UTC).

A [sixth run](./research/issue-184-live-r6-2026-11-19.md) repeats the read-only checks with 91 targeted tests; the
criterion is still an owner action and nothing is ticked.

A [seventh run](./research/issue-184-live-r7-2026-11-19.md) repeats the read-only checks with 91 targeted tests;
the criterion is still an owner action and nothing is ticked.

An [eighth run](./research/issue-184-child-stories-live-2026-11-19.md) re-reads the five child states live: all closed
as completed, 5 of 5; the checkbox is left for the owner.

For #109, the [live device monitoring evidence](./research/issue-109-live-device-monitoring-evidence-2026-11-18.md)
records a 2026-11-18 demo probe of IoT Hub connection state and a connectivity metric alert.
Hub `lastActivityTime` did not update; the #440 checkpoint and child-closure criteria stay unproven.
For #1818, the [live IoT map walkthrough evidence](./research/issue-1818-live-iot-map-walkthrough-evidence-2026-11-18.md)
records a 2026-11-18 demo run: nine synthetic messages through IoT Hub, an Event Hub route and Azure SQL, then
fresh and stale sensor status in the employee map, accessible list, stale filter and resident `#sec-sensors`
(desktop). No source change; the round 6 receiver fix stays unmerged.
The [receiver register fix note](./research/issue-1818-sensor-register-receiver-fix-2026-11-18.md)
lands that fix as a local candidate with a per-criterion proven or unproven table.
The [2026-11-19 retained-reading re-observation](./research/issue-1818-live-20261119-2026-11-19.md)
records a read-only desktop check of the deployed map, stale filter and resident `#sec-sensors` with
redacted output kept in the repository; the Hub to SQL leg was not re-run.
The [round r3 re-observation](./research/issue-1818-live-r3-20261119-2026-11-19.md) repeats the read-only check
at 14:14 UTC with the same result; the Hub to SQL send leg stays unproven from `main`.
The [2026-11-19 criteria reconciliation](./research/issue-1818-criteria-reconciliation-2026-11-19.md) corrects the stale statement that the receiver register fix is off `main` and tables each criterion.
For #2008, the [synthetic demo workbook and import evidence](./research/issue-2008-demo-workbook-import-evidence-2026-11-18.md)
adds a generated `.xlsx` (generator in `tools/`), its local row-level preview and a run of the deployed CSV check
with the staff test sign-in; conflicts show only locally because the web screen reads CSV only. No source change.
The [issue 144 live hosting probe](./research/issue-144-live-hosting-2026-11-22.md) records digest-pinned images, live non-root proof, a writable root file system and no pipeline run.
The [issue 144 live hardening re-probe](./research/issue-144-live-hardening-reprobe-2026-11-23.md) adds an offline verifier and records live `NoNewPrivs` 1, empty effective capabilities, a writable root file system and no pipeline run.
The [issue 144 hardening receipt](./research/issue-144-live-hardening-receipt-2026-11-23.md) records the guard enforced on every app and job and a live application process that is non-root with NoNewPrivs and empty capability sets; read-only root stays unproven.

The [issue 144 worker image mapping note](./research/issue-144-worker-image-mapping-2026-11-23.md) records an offline test tying Bicep workloads, the pipeline image mapping and shipped worker modules together; pipeline provenance stays unproven.
The [2026-11-22 re-verification](./research/issue-2008-live-rerun-2026-11-22.md) repeats the local preview and the deployed run with a per-criterion table.
The [web `.xlsx` import note](./research/issue-2008-web-xlsx-import-2026-11-22.md) records the
local proof that the "Check a spreadsheet" screen previews the workbook with mapping and conflicts.
The [deployed `.xlsx` proof](./research/issue-2008-live-xlsx-deployed-2026-11-22.md) shows the same screen on the demo with the staff sign-in. The [close-out re-proof](./research/issue-2008-closeout-live-2026-11-23.md) repeats it on API revision 0000054. The [r3 re-proof](./research/issue-2008-live-reproof-r3-2026-11-23.md) repeats it on API revision 0000055.
For #146, the [live monitoring evidence](./research/issue-146-live-monitoring-evidence-2026-11-18.md)
records a 2026-11-18 demo run: installed alert inventory, a fired test alert, throwaway job-failure,
IoT and workbook deployments, and the private-link limit that blocks workbook rendering and the poison-queue proof.
A [re-run](./research/issue-146-live-monitoring-rerun-2026-11-18.md) adds a job-failure alert that fired on the real failed-job signal (Total aggregation; the Maximum shape did not) and lists the gaps.
A [second pass](./research/issue-146-live2-monitoring-evidence-2026-11-18.md) retains redacted raw output of the installed alerts, fired alerts, job metric and query-access state.
A [2026-11-19 triage](./research/issue-146-live-triage-2026-11-19.md) records a fresh read-only inventory and states that the only buildable item is an `infra/` change needing the full tier.
A [2026-11-19 re-check](./research/issue-146-live4-monitoring-2026-11-19.md) confirms the same installed inventory and classifies every unticked criterion as infrastructure-scope, private-link-blocked or human-owned.
A [2026-11-22 pass](./research/issue-146-live5-monitoring-2026-11-22.md) adds source for a SQL DTU alert and a receiver job failure alert, with a live read-only inventory and a per-criterion result.
A [2026-11-23 pass](./research/issue-146-live6-monitoring-2026-11-23.md) adds an offline classifier for the live alert inventory (job, poison, ledger digest, IoT) with regression tests; coverage stays partial.

A [2026-11-23 pass](./research/issue-2314-alerts-runbooks-2026-11-23.md) adds a saved search for AI usage by capability and period with unreconciled variance, and a per-criterion result.

A [round 2 note](./research/issue-2314-alerts-runbooks-r2-2026-11-23.md) records a test tying the saved query to the emitted usage line.

A [round 3 note](./research/issue-2314-alerts-runbooks-r3-2026-11-23.md) records a structured-log regression test and a read-only live run of the saved query.

A [2026-11-23 pass](./research/issue-146-live6-monitoring-2026-11-23.md) executes the workbook queries live now that workspace query access is open, fixes a failing AI variance query and records what stays unproven.

A [2026-11-23 ingress pass](./research/issue-146-live7-monitoring-2026-11-23.md) finds the availability, errors and latency tiles read empty Application Insights tables, adds a workbook tile on Container Apps ingress logs that returns live data, and records what stays unproven.

A [2026-11-25 live pass](./research/issue-146-live8-monitoring-2026-11-25.md) re-observes the installed alerts, executes every source workbook query live, finds the deployed workbook two items behind source and records a blocked poison-queue provocation.

A [2026-11-26 live pass](./research/issue-146-live9-monitoring-2026-11-26.md) enables the demo candidate alerts, adds the receiver failure alert and redeploys the 14-item workbook; firing, named owners and Portal render stay unproven.

A [2026-11-26 live pass](./research/issue-146-live10-monitoring-2026-11-26.md) finds the job, poison-queue, IoT and ledger alerts now installed and enabled (two jobs uncovered, four legacy rules orphaned), executes all eight workbook queries live and records a proven or unproven result per criterion.

A [2026-11-29 pass](./research/issue-146-live11-job-health-2026-11-29.md) adds a job execution health workbook tile, proves its query live against the demo workspace and restates the per-criterion result.

A [pass 12 note](./research/issue-146-live12-alerts-and-replica-health-2026-11-29.md) adds a workspace-wide job failure-event alert rule and an app replica health tile, proves both queries live and restates the per-criterion result.

For #1258, the [archive ancestor durability evidence](./research/issue-1258-archive-ancestor-durability-2026-11-18.md)
records that main already syncs new archive ancestors before confirming; criteria 1-4 are proven offline and criterion 5 is a process gate.

A [second run](./research/issue-1258-live-closure-r2-2026-11-18.md) adds real ext4 `strace` syscall order and a kernel-injected fsync EIO
for the first publication; criterion 5 stays unproven for the demo and no crash proof is claimed.
A [third run](./research/issue-1258-live-r3-2026-11-18.md) repeats both proofs on current main and adds the API wiring tests.
A [fourth run](./research/issue-1258-live-r4-2026-11-19.md) repeats the ext4 syscall order and local checks at 910adb0a1; criterion 5 stays unproven.
A [fifth run](./research/issue-1258-live-r5-2026-11-19.md) records the per-criterion table at 309635e29; criterion 5 stays unproven.
A [sixth run](./research/issue-1258-live-r6-2026-11-21.md) adds a mutation check that shows the ancestor regression failing without the parent sync; criterion 5 stays unproven.
An [eighth run](./research/issue-1258-live-r8-2026-11-23.md) repeats the mutation check at head 342fad401d and confirms live revisions 0000054 and 0000026; criterion 5 stays unproven.
A [ninth run](./research/issue-1258-1259-live-r9-2026-11-23.md) covers #1258 and #1259 at head 9dbfab6f56 with a mutation check for each fix; the process criteria stay unproven.
A [tenth run](./research/issue-1258-live-r10-2026-11-23.md) adds a real-process race test for first publication into a missing nested archive; criterion 5 stays unproven.

For #2116, the [drill criterion classification](./research/issue-2116-drill-criterion-demo-classification-2026-11-23.md) records the witnessed suspension drill as owner-gated and unproven for the demo.

For #189, the [simulator run controls live evidence](./research/issue-189-simulator-run-controls-live-evidence-2026-11-18.md)
records a 2026-11-18 demo check of the budget alerts, hub owner tag and deterministic owner, time-limit and alert controls; no simulator job is deployed.
A [second pass](./research/simulator-run-controls-live-189-2026-11-18.md) adds a signed-in probe of the deployed admin endpoint (403 for staff; no administrator role granted), an offline start, stop and capacity exercise with raw output, and the USD 5.16 observed spend.

A [third pass](./research/simulator-run-controls-live-189-r3-2026-11-18.md) re-reads the live budgets and hub, runs the run meter on a real clock (time-limit halt) and records that budget alert recipients are noreply or invalid addresses; criterion 3 stays unproven as a live conjunction.

A [deployed run-control verifier](./research/issue-189-live-state-verifier-evidence-2026-11-18.md) adds `synthetic.run_live_check` (code and tests) and its read-only live result: owner tag, B1 tier, USD 25 budget and both alerts pass; recipients are noreply addresses, so alert delivery stays unproven.

A [fifth pass](./research/issue-189-live-r5-2026-11-19.md) runs the simulator loop live on the demo hub under an owner and a hard expiry (halt observed), matches the hub budget by resource scope in the verifier, and keeps alert delivery unproven.
A [fourth pass](./research/issue-189-live-20261119-2026-11-19.md) re-runs the verifier (five of six checks pass; both alert recipients unreachable), records the per-criterion status and concludes that no buildable gap remains for the demo.

For #138, the [CI/CD OIDC and what-if live evidence](./research/issue-138-live-cicd-oidc-evidence-2026-11-18.md)
records a 2026-11-18 read-only demo run: a live what-if of the real template, the post-deployment
smoke checks against the demo API, the fail-closed environment gate and the unconfigured OIDC,
environment and runner prerequisites. All six criteria stay unticked.

A [second run](./research/issue-138-live-cicd-pipeline-run2-evidence-2026-11-18.md) repeated the audit from a clean
worktree with the same outcome: the what-if and smoke checks pass, while the OIDC variables, protected
environments, runner and image release remain unconfigured and unobserved.

A [third run](./research/issue-138-live-r3-2026-11-18.md) retains sanitised raw outputs, finds that
`summarize_plan` refuses the live what-if (14 Unsupported entries) and gives a per-criterion proven or unproven table;
nothing is ticked.

A [fourth run](./research/issue-138-live-r4-2026-11-18.md) repeats the probes with retained output and finds
the same state (0 federated credentials, 0 runners, no protected environments, 0 `src-deploy.yml` runs); nothing is ticked.

A [fifth run](./research/issue-138-live-r5-2026-11-18.md) adds a regression test that `summarize_plan` rejects an
`Unsupported` what-if entry (production code already did) and repeats the settings checks; nothing is ticked.

A [sixth run](./research/issue-138-live-r6-2026-11-19.md) adds a read-only `verify-federation` check for criterion 1
(exact issuer, audience and environment subject, no client secret); live identities hold 0 credentials, so it fails
closed and nothing is ticked.
A [seventh run](./research/issue-138-live-r7-2026-11-19.md) rechecks live state read-only: unchanged, all six criteria
still need admin or human setup, no source change.

A [seventh run](./research/issue-138-live-r7-2026-11-19.md) rechecks GitHub and Azure read-only: state is unchanged,
every remaining criterion needs owner settings or a pushed run, and nothing is ticked.

An [eighth run](./research/issue-138-live-r8-2026-11-19.md) repeats the read-only checks with the same result. A [ninth run](./research/issue-138-live-r9-2026-11-19.md) repeats them again with the same result. A [tenth run](./research/issue-138-live-r10-2026-11-19.md) adds a repository secret scanner (`tools/check-repo-secrets.py`) for the repository half of criterion 6. An [eleventh run](./research/issue-138-live-r11-2026-11-22.md) re-probes live GitHub and Azure configuration (still no federated credential, protection rule or runner) and proves the post-deployment check logic against the live demo API.

A [seventh run](./research/issue-138-live-r7-2026-11-19.md) rechecks GitHub and Azure read-only: state is unchanged,
every remaining criterion needs owner settings or a pushed run, and nothing is ticked.

For #118, the [hardened deployment live evidence](./research/issue-118-hardened-deployment-live-evidence-2026-11-18.md)
records the Azure Policy and Defender decision and read-only live probes (enactment not proven).
A [rerun](./research/issue-118-live-20261118T1512Z-2026-11-18.md) retains sanitised raw outputs and adds a per-criterion table;
the decision is proven for the demo, while live Defender tiers stay unreadable (AuthorizationFailed).

For #117, the [live scan evidence](./research/issue-117-live-scan-evidence-2026-11-18.md)
proves refusal of unsafe uploads on the demo's synthetic scanner (Defender for Storage is off; clean path and legal hold
live unproven). A [second pass](./research/issue-117-live-r2-audit-2026-11-18.md) corrects that reading: Defender
for Storage malware scanning is enabled on the demo account, but the app still runs the synthetic scanner
(`ZF_SCANNER` unset), so the real engine stays unproven for the app path. A
[third pass](./research/issue-117-live-r3-closure-2026-11-18.md) reconfirms both results and records why the
`ZF_SCANNER=defender` change was not made for the demo. A [fifth pass](./research/issue-117-live-r6-2026-11-19.md)
re-confirms the enabled engine, and a direct probe was blocked by storage network rules. A [sixth pass](./research/issue-117-live-r7-2026-11-19.md)
re-runs the scan tests with no change in the remaining gap. A [seventh pass](./research/issue-117-live-r8-2026-11-23.md)
adds tests for the real Defender tag reader and scanner factory fail-closed edges.

For #111, the [sensor analysis live evidence](./research/issue-111-sensor-analysis-live-evidence-2026-11-18.md)
records that the unticked R1 to R3 criterion cannot be proven on the demo: R2 and R3 need named human
sign-off and R1 lacks the official standards texts. Read-only demo probes are recorded.

A later #111 re-run, the [signed-in sensor evidence](./research/issue-111-live2-sensor-evidence-2026-11-18.md),
retains raw test output and a redacted staff-signed sensors payload; the R1 to R3 disposition is unchanged.

A third #111 re-run, the [live sensor evidence](./research/issue-111-live3-sensor-evidence-2026-11-18.md),
re-confirms C1 and C2 as engineering evidence on revision 0000032; R1 to R3 stays unproven.

An [R1 to R3 research gate guard](./research/issue-109-research-gate-guard-2026-11-19.md) now rejects a sourced sensor threshold label without R1 to R3 references; the epic table lists what stays unproven.

For #1288, the [quality sensor live evidence](./research/issue-1288-live-quality-sensor-evidence-2026-11-18.md)
records a 2026-11-18 demo read and denial probe plus local mock-provider and SQL Server runs. Criteria 4
and 8 cannot be proven on the demo (no approved release record, no simulator run); criteria 3 and 5 to 7
are proven as local engineering evidence only.

For #1288, the [second live re-verification](./research/issue-1288-live-r2-quality-sensor-evidence-2026-11-18.md)
records fresh retained readings on the demo and an unchanged release gate (no model call); criteria 3 to 8
stay unticked.

For #1288, the [third live audit](./research/issue-1288-live-r3-quality-sensor-evidence-2026-11-18.md)
adds a screenshot of the real sensor panel (stale reading, missing pre-retrofit context), a read-only probe with
no model call and a local test re-run; criteria 3 to 8 stay unticked.

For #1288, the [fourth audit](./research/issue-1288-live-r4-quality-sensor-evidence-2026-11-19.md)
re-runs 304 local sensor tests and a read-only Azure probe; no code gap in criterion 3, criteria 3 to 8 stay unticked.
The [fifth audit](./research/issue-1288-live-r5-quality-sensor-evidence-2026-11-19.md) repeats this with 272 tests; the result is unchanged.
The [sixth audit](./research/issue-1288-live-r6-quality-sensor-evidence-2026-11-21.md) sees the live simulator feeding two homes and the Quality model blocked at release admission; criteria 4 and 8 stay unproven.

The [eighth audit](./research/issue-1288-live-r8-quality-sensor-evidence-2026-11-22.md) sees seven homes with fresh live readings, 92 focused tests OK and the Quality model still blocked at release admission; criteria 4 and 8 stay unproven.

The [ninth audit](./research/issue-1288-live-r9-quality-sensor-evidence-2026-11-22.md) re-confirms current main, 92 focused tests OK, seven homes with fresh live readings and the release-admission block; it also records a forecast endpoint 503/504 after another worker's rollout. Criteria 4 and 8 stay unproven.
The [tenth audit](./research/issue-1288-live-r10-quality-sensor-evidence-2026-11-23.md) repeats the checks on revisions 0000054 and 0000026: 92 focused tests OK, seven homes with fresh live readings, the release-admission block unchanged and the forecast endpoint back to 200. Criteria 4 and 8 stay unproven.

The [eleventh audit](./research/issue-1288-live-r11-quality-sensor-evidence-2026-11-23.md) repeats the checks on revisions 0000055 and 0000027: 272 focused tests OK, seven homes with fresh live readings and the release-admission block unchanged. Criteria 4 and 8 stay unproven.

The [twelfth audit](./research/issue-1288-live-r12-quality-sensor-evidence-2026-11-23.md) repeats them: 531 focused tests OK, seven homes with fresh live readings and the release-admission block unchanged. Criteria 4 and 8 stay unproven.

The [thirteenth audit](./research/issue-1288-live-r13-quality-sensor-evidence-2026-11-23.md) closes a code gap: physically impossible retained readings now carry an `implausible_readings` marker into the Quality model snapshot and block the proactive request and the autonomous flag. Criteria 4 and 8 stay unproven.

The [fourteenth audit](./research/issue-1288-live-r14-quality-sensor-evidence-2026-11-23.md) downgrades an autonomous flag when a cited reading is corrected to an impossible value after capture. Criteria 4 and 8 stay unproven.

The [fifteenth audit](./research/issue-1288-live-r15-quality-sensor-evidence-2026-11-26.md) found the owner demo override never reached the assistants hold (fixed in source, not deployed) and kept criteria 4 and 8 unproven live.

The [sixteenth audit](./research/issue-1288-live-r16-quality-sensor-evidence-2026-11-29.md) made the first real model call on retained readings (4189 tokens) and fixed a start-up migration defect; criteria 4 and 8 stay unproven.

A [2026-11-27 re-verification](./research/issue-2164-bound-entra-scope-2026-11-27.md) confirms roster-bound Entra staff inherit roster scope and revocation in `assistants.authorize` (delivered by #2274) and adds a bound view_only denial test. A [2026-12-01 note](./research/issue-2164-view-only-core-actors-2026-12-01.md) adds the view_only refusal to the bulk edit, form and resident recorder actors in core.

The [receiver failure diagnosis](./research/issue-2201-live-receiver-failure-2026-11-21.md) records why `job-live-receiver` failed every run and the bounded-window fix; deployment and the store/map proof stay open (#2201).

The [receiver proof](./research/issue-2201-live-receiver-proof-2026-11-21.md) adds the captured failure code `SENSOR_SQL_UNAVAILABLE`, the SQL retry fix, the live store and map readings proof and the per-criterion table (#2201).

The [three-run proof](./research/issue-2201-live-three-runs-2026-11-22.md) records three consecutive scheduled Succeeded runs of the receiver on the current image (#2201).

The [receiver recheck](./research/issue-2201-live-receiver-recheck-2026-11-22.md) lists every scheduled run since the 2234 merge with who started it: 12:00, 12:30 and 13:00 UTC Succeeded, 13:30 Failed, failure logs unreachable, map 200 with 443 items (#2201).

The [receiver log causes](./research/issue-2201-live-receiver-logs-2026-11-22.md) read the console logs now that the workspace answers: SQL saturation caused the SQL failures, 13:30 was `IOT_CALLBACK_FAILED`, and 14:00 and 14:30 UTC Succeeded after the S3 scale (#2201).

The [AI answers diagnosis](./research/issue-2245-live-2026-11-22.md) explains why the demo employee chat used rules only (open suspension SUS-1) and why the resident chat said the AI exercise had ended, with the fixes, the resident rollout and a per-criterion table for 2245 and 2243.

The [receiver streak note](./research/issue-2201-live-receiver-streak-2026-11-22.md) records the 14:00, 14:30 and 15:00 UTC scheduled successes, no recurrence of `IOT_CALLBACK_FAILED` (its exception type is dropped by the handler), and a fresh map probe with readings to 15:20Z (#2201).

The [receiver S3 streak](./research/issue-2201-live-receiver-s3-streak-2026-11-22.md) records nine consecutive scheduled Succeeded runs (14:00 to 18:00 UTC) on image 541068, SQL on Standard S3 with an 89 percent peak and no failed connections, and a fresh map probe (#2201).

The [live rollout note](./research/issue-2202-live-deploy-2026-11-22.md) records the image-only deploy of the merged demo changes, the receiver deadline fix and a per-issue proven/unproven table for 2191, 2192, 2193, 2195 and 2201.

The [issue 2255 backfill note](./research/issue-2255-backfill-2026-11-22.md) records the backfill of `aware_at` and a reference response target on the synthetic demo hazards, run through the demo API replica, with before and after safety-queue proofs.

The [live demo smoke](./research/issue-2202-demosmoke-2026-11-22.md) records a desktop Playwright run on the deployed demo API and resident app with screenshots, three defects (2243, 2244, 2245) and a per-criterion table for issue 2202.

The [issue 2245 chat note](./research/issue-2245-live-2026-11-23.md) finds the live demo has no generative chat answers because a leftover AI suspension holds them (already stated in the banner), and makes a busy SQL write lock on chat thread creation answer 503 instead of 500.

The [issue 2245 recheck](./research/issue-2245-recheck-2026-11-23.md) reproduces the thread creation 500 live on revision 0000055 under a busy SQL write lock, with the fix not yet deployed and the AI suspension unchanged, plus a per-criterion table.

The [issue 2245 live recheck on revision 0000059](./research/issue-2245-live-2026-11-24.md) shows chat still rules-only live because the owner override is disabled by `ZF_ENV=production`; the source fix keys it on the demo profile, with a per-criterion table.

The [issue 145 audit 8](./research/issue-145-live-20261124-2026-11-24.md) records read-only Azure SQL backup settings (Local redundancy, 14 days) and fixes a restore defect: suspended and revoked releases are now kept in a register outside the database and reapplied after a restore (SQLite-tested, not run against a live restore).

The [issue 145 audit 9](./research/issue-145-live-20261124T1026Z-2026-11-24.md) repeats the read-only Azure SQL observation and fixes a second restore defect: spent assistant allowance is closed (fail closed) after a restore instead of reappearing as headroom (SQLite-tested; backup redundancy and #121 retention still unproven).

The [issue 2245 end-to-end override test](./research/issue-2245-live-010431-2026-11-24.md) proves on the SqlStore that the override admits one chat model call under an open suspension with the live env shape; the live "Model calls: 1" proof still needs a new revision.

The [issue 2245 revision 0000060 recheck](./research/issue-2245-live-101805-2026-11-24.md) shows thread creation 8/8 live 200, live model calls in the logs, and that the demo chat meter's 20 calls per UTC day cap then holds questions with a misleading "assistant is not available" reply; it adds a cap-exhaustion regression test and a per-criterion table.

The [issue 2245 budget-hold fix and revision 0000066 recheck](./research/issue-2245-live-151955-2026-11-24.md) records thread creation 8/8 live 200, the spent daily allowance, a local fix that replaces the misleading "assistant is not available" reply for budget holds, and a per-criterion table.

The [issue 2245 live recheck of 2026-11-25](./research/issue-2245-live-2026-11-25.md) records the widget proof of "Model calls: 1" on revision 0000076 after midnight UTC, a ledger hold (`liability-unknown`) that showed misleading wording before it, a local wording fix, and the per-criterion table.

The [issue 2245 recheck after revision 0000086](./research/issue-2245-live-20261126T052140Z.md) records 16 of 16 thread creates at 200, no model call because the call budget stayed held past the UTC hour boundary, the hourly wording fix and what stays unproven.

The [issue 2245 recheck on revision 0000136](./research/issue-2245-live-20261127T125527Z.md) records 13 of 13 thread creates at 200, rules-only asks that state the spending hold plainly, and a bounded retry of the two chat audit writes.

The [issue 2245 client retry of a busy thread create](./research/issue-2245-live-20261127T220700Z.md) maps the demo image tag demo-337d3999d5 to a commit that holds the audit-write retry and records the browser retry of a handled lock-busy 503 on chat thread creation.

The [issue 2245 live model-call proof on revision 0000149](./research/issue-2245-live-20261127T174551Z.md) records a free-form case question that called the model ("Model calls: 1", API model azure-openai), a widget answer replaced by the rules answer after the source check, and slow but successful thread creates.

The [issue 2245 live recheck of 2026-11-26](./research/issue-2245-live-2026-11-26.md) records revision 0000079 (threads 8 of 8, widget "Model calls: 1"), the hourly demo budget slot that stops one held settlement pausing the model all day, and the per-criterion table.

The [issue 2245 browser gateway error note](./research/issue-2245-browser-gateway-error-2026-11-23.md) records that the chat widget showed a JSON parser message when the ingress timed out an ask, the one-line client fix and its regression test.

The [issue 2245 SQL store override note](./research/issue-2245-override-sqlstore-2026-11-23.md) records that the owner-directed AI suspension override did not reach the SQL store, the local fix, and a live probe on revision 0000057 with a per-criterion table.

The [issue 2244 live re-verification](./research/issue-2244-live-r54-2026-11-22.md) records revision 0000054 healthy for 33 min with the start-up lock retry present, zero restarts and a clean second-replica start; the held-lock test stays unproven.

The [live chain note](./research/issue-184-live-chain-2026-11-22.md) records read only proof that scheduled simulator runs reach IoT Hub, the receiver and the employee map (288 `SYN-` devices, hub ingress equal to egress, fresh case readings), the clean secret scan and the unproven resident live view (#184).

The [live re-check note](./research/issue-184-live-recheck-2026-11-23.md) re-proves the three criteria for the demo (sub-issues closed, rejection tests, 0 secret patterns in 260,243 live log rows) and states live message-body secret absence as unproven (#184).

The [simulator CLI leak guard note](./research/issue-184-live-cli-leak-2026-11-23.md) records a hostile-environment probe of `live_simulator.main` and its regression test (#184).

The [body-read attempt](./research/issue-184-live-bodyread-2026-11-23.md) shows the Event Hubs namespace is network-private (public access disabled), so live message-body secret absence stays unproven for the demo (#184).

The [2118 walkthrough note](./research/issue-2118-live-iot-map-walkthrough-2026-11-23.md) records the 2026-11-23 read only Hub to receiver to employee map walkthrough on revision 0000054 (fresh reading 79 s old, per message SQL hop inferred, resident view stored only) (#2118).

The [live proof of the merged demo fixes](./research/issue-2202-deployproof-2026-11-22.md) records a desktop Playwright check of 2255, 2253, 2254, 2256 and the map on revisions 0000051 and 0000023 (passes), and shows generative AI answers still blocked by an open suspension and the resident ledger expiry, with screenshots and a per-item table.

The [issue 2254 run 3 note](./research/issue-2254-live-r3-2026-11-23.md) records a fresh live desktop check that the Overview tile, map markers, All cases list and API all show 23 safety issues, and a test that asserts the map count against the tile and list.

The [issue 2254 run 4 note](./research/issue-2254-live-r4-2026-11-23.md) reproduces the 3 versus 4 safety count on the code by reverting the stale-column repair, shows the regression test fails without it, and re-checks tile, map and list by case id on the live demo (23, 23, 23).

The [issue 2254 run 5 note](./research/issue-2254-live-r5-2026-11-23.md) adds a regression test for the over-counted stored safety column (released hazard or closed case), proves it fails without the repair, and re-checks tile, map and list live on revision 0000056 (23, 23, 23).
The [issue 2254 run 5 note](./research/issue-2254-live-r5-2026-11-23.md) closes the same stale-column class for the support, long-wait and funding filters by extending the SQL identity repair, with a regression test that fails without it.

The [chat ask latency note](./research/issue-2245-chattimeout-2026-11-22.md) records live probes of the demo employee chat ask (no 120 s hang reproduced, one 19.4 s write-lock 500), the SQL write-lock explanation, the meter seeding fix and a per-criterion table for issue 2245.

The [thread creation 500 note](./research/issue-2245-thread500-2026-11-22.md) records the console evidence of the `ProgrammingError` 500, a 12-create live probe with no 500, one regression test and a per-criterion table for issue 2245.

The [final live proof](./research/issue-2202-finalproof-2026-11-22.md) records a desktop check of API revision 0000053 and resident revision 0000025 (10 employee chat asks in 3.1 to 5.4 s, map, xlsx check-a-spreadsheet, resident chart, safety count, handoff waiting view, AI hold label) with a per-criterion table for issue 2202.

The [2026-11-23 coverage note](./research/issue-2202-live-2026-11-23.md) measures homes with readings across the whole map (261 of 443) with `tools/demo_readings_coverage.py` and rechecks the resident consent checkbox on revision 0000028.
The [deployed hardening check](./research/issue-2202-live2-2026-11-23.md) proves `ZF_CONTAINER_HARDENING=enforced` on the API, resident, agents apps and both live jobs, and adds the check to `tools/demo_preflight.py`.

The [2026-11-24 live re-proof](./research/issue-2202-live-r68-2026-11-24.md) re-proves revision health, hardening, sensor charts, map gauges, the consent checkbox, chat routing and readings coverage (262 of 443 homes) on API 0000068 and resident 0000030, with a per-criterion table and the unproven items (image provenance, rollback drill).

The [2026-11-25 live proof](./research/issue-2202-live-r72-2026-11-25.md) re-proves the #2202 criteria on API 0000072, records a 503 on the Home sensors tab under SQL write-lock contention, fixes it in source (sensor reads use the lock-free read connection) and lists what stays unproven.

The [second 2026-11-27 live proof](./research/issue-2202-live-2026-11-27-r2.md) repeats the #2202 criteria under a running receiver with a corrected chat routing probe; provenance and a rollback drill remain unproven.

The [third 2026-11-27 live proof](./research/issue-2202-live-2026-11-27-r3.md) re-proves the criteria, records one chat 500 under SQL write-lock contention on the undeployed-fix image, and adds a question-save retry in source; provenance and a rollback drill remain unproven.

The [29 November live proof](./research/issue-2202-live-2026-11-29.md) re-proves the criteria, traces a chat 400 under SQL write-lock contention to a repeated committed save and fixes it in source (not deployed); provenance and a rollback drill remain unproven.

The [30 November live proof](./research/issue-2202-live-2026-11-30.md) re-proves revisions, hardening, charts, gauges, consent, routing (no chat 400 after the deployed audit-retry fix) and 58.9% readings coverage, and fixes the demo preflight so commit-tagged images pass; the rollback drill and job image provenance stay unproven.

The [evening 30 November live proof](./research/issue-2202-live-2026-11-30-r2.md) re-reads revisions, hardening, charts, gauges, consent and routing on the head-commit API image, and records the failing simulator job, stale readings and write-lock stalls as unproven or open items.

The [1 December rollback-target note](./research/issue-2202-live-2026-12-01.md) records the preflight change that names the revision to roll back to, with the live record.

The [second 2026-11-24 live re-proof](./research/issue-2202-live-r2-2026-11-24.md) repeats the revision, hardening, chart, gauge, consent, chat routing and coverage proofs (58.9% of homes with readings), diagnoses one Failed receiver execution at its window edge, records the fix, and corrects the job image digest statement, with a per-criterion table.

The [gates recheck](./research/issue-2202-gates-recheck-2026-11-22.md) re-reads API revision 0000054 and resident revision 0000026 and records the two owner gates for generative AI answers: the open suspension (scope all, 2026-11-18) and the resident ledger budget expiry.

The [issue 2243 live probe](./research/issue-2243-live-probe-2026-11-22.md) records the resident and API revisions, the resident AI chat falling back with `usage_limit` after the expiry fix, and a post-merge probe plan.

The [issue 2243 revision 0000026 re-verification](./research/issue-2243-rev26-2026-11-22.md) shows the resident chat still falling back with `usage_limit` on revision 0000026, names the ledger-expiry and SUS-1 owner gates, and holds a per-criterion table.

The [issue 2243 live re-verification of 2026-11-23](./research/issue-2243-live-2026-11-23.md) repeats the resident probe on revisions 0000026 and 0000054 (still usage_limit), confirms main already derives the expiry from the environment, and keeps the model-backed answer owner-gated on the private SQL ledger.

The [issue 2244 live re-verification of 2026-11-23](./research/issue-2244-live-2026-11-23.md) confirms live API revision 0000054 runs the same `mssqlstore.py` as main (start-up retry from #2273), adds read-only schema fast paths so start-up skips the write lock when nothing changes, and records C1 to C5 as proven or unproven.

The [issue 2244 live re-verification, run 2](./research/issue-2244-live-r2-2026-11-23.md) confirms revision 0000055 carries the start-up fast paths, shows two scale-out replicas exiting on a lock timeout in the law store start-up (not covered by the #2273 retry), and records the fix and the per-criterion table.

The [issue 2243 live re-verification, run 2](./research/issue-2243-live-r2-2026-11-23.md) repeats the probe about 1.5 hours later on the same revisions with the same `usage_limit` result and 70 passing targeted tests; only the owner-gated ledger criterion remains.

The [issue 2243 unverified AI reply diagnosis](./research/issue-2243-live-r3-2026-11-23.md) traces the generic label to the resident-mini deployment limit of 1 request a minute (HTTP 429) and adds named fallback reasons with a test.

The [issue 2243 missing expiry setting note](./research/issue-2243-live-r4-2026-11-23.md) names an unset or invalid `ZF_DEMO_EXPIRES_AT` instead of reporting that the AI exercise has ended, with a regression test.

The [issue 2255 live probe](./research/issue-2255-live-2026-11-22.md) shows that all 22 live safety hazards lack `aware_at` and `response_due_at`, so redeploying main alone would not show a target clock; the gap is seeded data, not src.

The [issue 2255 live re-verification](./research/issue-2255-reverify-2026-11-22.md) re-checks the safety queue clocks on revision 0000054 (22 of 22 hazard clocks, 17 overdue, 5 running, 0 unknown; read-only) with a per-criterion table.

The [issue 2255 live re-check of 2026-11-23](./research/issue-2255-live-2026-11-23.md) repeats the safety queue probe on revision 0000054 (22 of 22 clocks, 0 unknown), records the root cause of the open re-seed criterion and keeps it owner-gated.

The [issue 2117 classification](./research/issue-2117-live-2026-11-23.md) records that the one remaining nomination route criterion needs authorised human evidence and is owner-gated for the demo.

For #2195, the [chat routing proof](./research/issue-2195-chat-routing-2026-11-21.md)
records how employee and resident chat now show which agent handled each question and why,
with local browser evidence; the deployed demo apps are not yet updated.
The [live r5 note](./research/issue-2195-chat-routing-live-r5-2026-11-21.md) adds the live routing proof on revision 0000043, a clean pinned axe run, evidence that the chat 500s recur, and a local statement-serialisation fix that is not yet deployed.

For #144, the [container hosting live evidence](./research/issue-144-container-hosting-live-evidence-2026-11-18.md)
records a 2026-11-18 demo probe of the deployed apps: digest-pinned images, non-root
runtime, scale-out from 0 to 4 replicas under a 60 s load run, and the Container Apps
platform limit on read-only root file system and capability drop. No pipeline run
and no production scale are shown.
The [third run](./research/issue-144-hosting-proof-live-2026-11-18.md) retains redacted raw
output, reconciles the job count to eight and records a 120-client run with cold-start latency.
The [fourth run](./research/issue-144-live-r4-2026-11-18.md) re-probes revision `--0000032` (same image digest) and keeps
criteria 1 and 3 unproven: no `src-deploy.yml` run exists and only non-root is enforced in the deployed replica.
For the 2026-11-05 current-main contract, retention and handover boundary, see the
[fifth stabilization checkpoint](../architecture/cutover-evidence-pack.md#fifth-stabilization-checkpoint-current-main-sensor-contract-retention-and-handover-2026-11-05-refs-440-184-110)
(documentation only; the live-sim wire schema is not admitted by the main consumer and nothing is accepted).
The [2026-11-10 Azure configuration observation](./research/iot-sensor-analytics-research-plan.md#current-azure-configuration-observation-2026-11-10-refs-184-440)
records five read-only ARM metadata reads of the existing hub, consumer group, demo app and the two
Bicep-declared job names (both `ResourceNotFound`). It is configuration only: it shows no ingestion,
runtime or build proof, no execution, no budget or transport authority and no cost measurement, and
the whole #110, #140, #184 and #440 criteria stay open.
The [2026-11-17 epic 109 closure audit](./research/iot-sensor-analytics-research-plan.md#epic-109-closure-audit-against-main-eb51af5c9-2026-11-17-refs-109)
maps the children and criteria to merged evidence and lists the unmet criteria; documentation only, nothing
is ticked or closed and the epic stays open.
The [2026-11-12 narrow engineering design proposal](./research/iot-sensor-analytics-research-plan.md#narrow-engineering-design-proposal-2026-11-12-refs-184)
proposes run-specific correlation, receive semantics, an attempt fence, finite model admission and staged
minimal changes with approval handoffs; it is design only, changes no source, grants no approval and
ticks no criterion.
The [2026-10-30 composed local handover contract](./research/iot-sensor-analytics-research-plan.md#composed-local-handover-evidence-2026-10-30-refs-188)
adds same-model replay, strict reference-adjusted statistical tolerances and
whole-window SQL replay checks. It does not establish actual Hub-to-Azure SQL
or whole #188 acceptance.
The same synthesis records the bounded correction: actual global send-attempt
admission after setup, partial-construction cleanup and selected-snapshot
descriptor/frame provenance. Local regressions do not close live criteria.

For #146, the [monitoring runbooks and evidence/gap matrix](../../infra/monitoring-runbooks.md)
record the source-only job/IoT alert candidates, aggregate operations workbook,
existing alert/budget catalogue and corrected ledger 26-hour query range.
New candidates default disabled; proposed roles are not named appointments.
Actual cost/AI metering and variance remain Unknown/unreconciled, and existing
diagnostic privacy exclusion, poison signals, RAI incident integration and live
owner/threshold approvals remain unmet. No deployment or issue closure follows.
The runbook's Demo Routing Decision section records owner decision
`keep_console_alerts_for_demo`: the demo keeps console log export for the
ledger alerts and defers candidate `9c2a59f6` to production.

The [16 November OTel contract](../../infra/monitoring-runbooks.md#explicit-otlp-instrumentation-2026-11-16)
adds opt-in, content-free OTLP spans/metrics and restricted audit correlation,
with offline coverage and explicit live/SLO gaps. Direct Azure export is deferred
after SDK inspection found implicit metadata and secondary traffic. Agent 365
remains a conditional future proposal with unresolved content-schema/privacy
compatibility, not a substitute for domain controls or meaningful explanations.

For #115, the [live digest mismatch alert proof](./research/digest-verification-alert-live-2026-11-18.md)
records a forced mismatch on a copy, the verifier alert marker and the fired Azure Monitor alert on the demo;
the retention lock stays deferred to production (#1908).

For finance #96/#98/#99, the
[working field-review contract](../../src/core/README.md#unapproved-working-field-review-96-98-99)
and [authenticated endpoint](../../src/api/README.md#working-form-review-and-held-finance-decisions-96-98-99)
describe isolated draft reviews, source-linked diagnostic manifests and durable
Held decision records. Every schema remains Unapproved; approved-rule
validation/reviewed export and actual Board OD-12/15 envelope/tolerances are
unavailable. The pause signal is diagnostic only, not a programme-wide release
or live-activity hold. Synthetic engineering checks do not approve financial
inputs or establish whole-issue acceptance.

For #140/#184, the [bounded 2026-10-29 existing-hub reconciliation](../../infra/README.md#bounded-existing-hub-exercise-2026-10-29-refs-140-184-137)
records owner-approved USD10/month B1/one unit within USD5 additional through
October31, reuse of the deployed hub and successful metrics-only diagnostic
reconciliation. No new hub, endpoint, role or service key was created. Missing
operator registry data permission and the unapproved custom receive adapter
block live-to-SQL and resident-gauge acceptance; actual local SQL evidence is
not live transport. The following source-only production model remains separate.

The [2026-11-03 before-and-after score record](../architecture/cutover-evidence-pack.md#rubric-before-and-after-score-record-2026-11-03-refs-198-203)
records 77 before cut-over and 77 after cleanup (no dip) for #198 and #203.

For #198, the [rubric src counting reconciliation](../architecture/cutover-evidence-pack.md#rubric-src-counting-reconciliation-2026-10-27)
records the 47/100 pre-migration baseline, carried migration snapshots and
actual #499 retirement score of 77/100 against 77/100. Registry removals
already merged in #295/#300/#302; source/tests/manifests/Dockerfiles are counted
without extra globs. The original 2026-10-27 test reassessment repaired
seed/trigger assumptions but retained one unrelated deck-selection failure
and seven missing-runtime skips. The 2026-10-29 integration keeps main's
rubric and scenario manifest, not those original rubric edits; historical
test counts are not current-candidate results.
The [2026-10-30 synchronization](../architecture/cutover-evidence-pack.md#current-main-synchronization-2026-10-30)
retains the same upstream-input and history-preservation boundaries on the
latest reviewed main; publication and hosted checks remain coordinator-owned.
The [PR #507 review correction](../architecture/cutover-evidence-pack.md#pr-507-review-correction-2026-10-30)
distinguishes the original and integrated frozen diffs, discarded fixtures/guide
edits and current 355 passed/18 failed/seven skipped results. B6 recovery requires
an actual registered artifact change in a later PR, not the unscored rubric guide.
Missing fresh historical comparisons and the original registry sequencing
remain acceptance gaps; no migration-attributed gain or whole-issue closure
is inferred.

For #521, the [January resident authority source renewal](../../infra/README.md#january-authority-source-renewal-2026-10-28-refs-521)
sets the shared exclusive serving end to 2028-01-01T00:00:00Z (extended to 31 December 2027 by the owner's 2026-11-03 decision) and documents
conditional credential/SQL rotation and added-cost assumptions within USD700. The live resident demo `ZF_DEMO_EXPIRES_AT` was aligned to 2028-01-01T00:00:00Z on 2026-11-04, recorded in the [live redesign deploy note](./research/ux/zava-forward-prototype-profile-review.md#live-redesign-deploy-and-signed-in-walkthrough-2026-11-04-refs-462-refs-521).
Live apply, January funding/headroom and owner verification remain pending;
the separate paid-inference cutoff is unchanged. The guide records fresh
2026-10-30 local domain, HTTP/helper and disposable SQL migration evidence,
including explicit integration skips and pre-existing infra static findings;
these do not establish live or publication acceptance.

For #140, the [IoT infrastructure decision and budget](../../infra/README.md#iot-hub-issue-140-adr-0003-decision-6)
and [ADR 0003 dated authorization](../adrs/0003-journey-derived-capabilities-runtime-fit.md#source-only-infrastructure-authorization-2026-10-27-refs-140)
record B1/one unit in `ama`/`uksouth`, private keyless Event Hub routing,
metrics-only diagnostics and a USD60/month model inside the overall USD700
cap. The old built-in-endpoint receiver role was not a supported Entra path;
connection/identity logs also contain device IDs. Bootstrap omits endpoint
registration until separately approved sender-role propagation verification.
These are source-only definitions and local checks, not Azure what-if,
provisioning, actual budget headroom, credential issue or OD-43 acceptance.

For #179, the [dated indoor-envelope correction and criterion audit](./research/iot-sensor-analytics-research-plan.md#indoor-record-derived-envelope-correction-2026-10-27-179)
records v2 per-outdoor-pair dwelling/household-derived bounds in both projection
paths, replacing the fixed 8 C and 15..98% exercise clips. Model inputs,
coefficients and bounded-noise parameters remain exercise values. The pinned
public 17,544-hour ERA5 record supplies regression evidence, not calibrated
indoor physics, a safety threshold, OD-43 or whole-parent/live PRD acceptance.
The [snapshot versioning correction](./research/retrofit-synthetic-data/README.md#determinism-manifests-and-refresh-policy-2026-10-15)
distinguishes the intentionally changed v2 indoor model from new containing
snapshot versions and their version-bound golden; published historical bytes
and unchanged scale/register goldens are preserved.

For #190/#192/#193/#194, the
[bounded R3 exercise pack](./research/iot-sensor-analytics-research-plan.md#bounded-r3-exercise-scenario-pack-2026-10-27-refs-190),
[sensor dictionary](./research/retrofit-synthetic-data/data-dictionary.md#sensor-data)
and [two-stage guide](../../src/core/README.md#two-stage-simulator-operation-and-limits-194)
record seven damp/data-quality cases, four retrofit cases, separate truth,
per-check results, confusion/sensitivity and exact climate provenance.
These are synthetic exercise overlays, not validated building physics,
diagnosis or actual works. The separate opt-in publisher has local engineering
evidence, not verified live operation. Actual #111/#133 test use, live acceptance,
R2 competent approval and agreed R3 limits remain unmet; no parent closure or
owner deferral is inferred.

For #218/#219, the [dependent-policy RAI binding](../../src/core/README.md#dependent-policy-rai-release-binding-218-219)
records ranking/checklist content invalidation and scripted review-mechanics
regressions. Unknown OQ-017 holders, #222 manifest approval, actual #223 reviewer
effectiveness, #221 witnessed acceptance and wider #220 challenge coverage remain
open. This engineering evidence does not close the epic or approve live use.

For #199-#203, the
[owner-authorized 2026-10-27 directory retirement](../architecture/cutover-evidence-pack.md#owner-authorized-directory-retirement-2026-10-27)
records explicit cut-over sign-off, local archive `v0.21.0`, removal of the
remaining pointer, current `src/` paths and intentional historical/defensive
reference exceptions. The [repository archive instructions](../../README.md#source-cut-over-archive)
give the owner-only tag push command. Original blocked/unchecked acceptance
evidence is preserved; no fresh deployment, full baseline parity, release or
post-merge rubric acceptance is inferred.

For #177, the [historical backfill stack boundary](./research/iot-sensor-analytics-research-plan.md#historical-backfill-stack-boundary-2026-10-27-refs-177)
preserves the original five-child blocked outcome and records the approved
continuation: paired ERA5 source, canonical stock-ID adaptation, opt-in composed
generator and aggregate evidence boundary. Synthetic-demo approval does not
establish private-stock equality, physical calibration or whole-issue acceptance.
The continuation's original Review remains Complete / Not accepted at its
original boundary. The owner-selected later implementation corrects RV-001:
actual granted-home counts and nominal row/stock metadata budgets are checked
before replay scratch or output. Bounded regression coverage includes forged
counts, accurate over-budget inputs and zero-granted selections. Current main
is integrated without rewriting child ancestry. The earlier failed ancestry
gate is preserved; a newly authorized scoped gate and exact-head publication/
hosted checks remain separate evidence, not implied by the fix.

The [resident advisory assistant design](../architecture/resident-assistant-prototype.md)
records #469's bounded own-case Azure OpenAI integration, deterministic
fallback, managed identity and permanent SQL-backed USD20 reservation ceiling.
The 2026-10-27 owner approval supersedes the historical USD5 proposal.
Dedicated Standard mini resources were provisioned in ama; SQL/runtime/live
activation evidence remains distinct from resource creation.
Its [2026-10-31 scope and AI contract](../architecture/resident-assistant-prototype.md#current-scope-and-ai-contract-2026-10-31)
records explicit owner scope/IoT priority, the newer bounded generated-answer
route and protected document facts. Existing model/cap/identity, deployment-off
settings and tariff expiry remain unchanged; local scripted checks do not
establish actual-model, live, manual accessibility or resident acceptance.

For tracking cleanup and native deck reproduction, use the
[retention policy](./method/tracking-retention-policy.md),
[exact archive restore map](./resources/tracking-retention-manifest.json),
[promotion receipt](./resources/tracking-retention-promotion.json) and
[current authoring guide](../capstone/source/README.md). The obsolete six-slide
recovery command is retired; its original inputs and findings are identified
by the [history retirement receipt](./resources/capstone-history-retirement-2026-12-04.json).
The 12 byte-preserved assurance files under [reports](./research/reports/)
retain original outcomes and siblings, including
[v0.7.0](./research/reports/2026-10-06/proper-warm-prd-v0-7-0/challenge-disposition.md),
[v0.11.0](./research/reports/2026-10-10/proper-warm-prd-v0-11-0/challenge-disposition.md)
and [v0.12.0](./research/reports/2026-10-10/proper-warm-prd-v0-12-0/challenge-disposition.md).
Required tracking evidence is retained locally; other originals remain in the
owner-confirmed private backup. Earlier selected previews remain separately
archive-backed, not live-local.
Promotion changes no approval or review gates.
For issue #440, the
[first bounded local stabilization checkpoint](../architecture/cutover-evidence-pack.md#first-bounded-local-stabilization-checkpoint-2026-10-23-440)
pins merged-main runtime inputs, BRD/PRD/ADR versions and covered journeys.
Focused/package checks and actual browser/SQL Server/Docker observations are
separate from the policy candidate. The native full run failed a1500ms SQL-read
benchmark at17383ms; three focused repeats passed but do not repair its failed
receipt. Native policy-host discovery remains Deferred. No total-product pass,
new confirmed code defect, acceptance tick, cloud/real-AI approval, final
publication receipt or PR is implied. Independent local lanes can continue.
For the 2026-11-05 parent-topic paired comparability integration, the
[sixth stabilization checkpoint](../architecture/cutover-evidence-pack.md#sixth-stabilization-checkpoint-parent-topic-paired-comparability-integration-2026-11-05-refs-440-128-123)
maps the diagnostic to the journey, ranking, release and cohort boundaries
(parent-topic observation only, not merged main; no defect confirmed and no
fairness, threshold or human acceptance is implied).
For the UI and cache recovery after #1214 and #1215, the
[seventh stabilization checkpoint](../architecture/cutover-evidence-pack.md#seventh-stabilization-checkpoint-current-main-ui-and-cache-recovery-2026-11-05-refs-440-96)
pins main `bb3a3b03` and records document identities and traceability; the
focused main checks were blocked by a held heavy lock and are unrun, not
passed, and no defect or acceptance is implied. A dated continuation records
that both focused checks later passed on exact current main `bb3a3b03`
(focused only; not a full receipt or any acceptance).
For the finance parent held-export manifest contract (#96), the
[ninth stabilization checkpoint](../architecture/cutover-evidence-pack.md#ninth-stabilization-checkpoint-finance-parent-held-export-manifest-contract-2026-11-05-refs-440-96)
(originally labelled eighth, corrected here) assesses `feat/finance-integration-93` `0472fd5d` separately from main and
dispositions the proposed required-history key (finance-parent source only;
local draft pending coordinator consumption; no approval, defect or acceptance is implied).
For the lifecycle parent quality evidence gate (#82, PR 1226), the
[tenth stabilization checkpoint](../architecture/cutover-evidence-pack.md#tenth-stabilization-checkpoint-lifecycle-parent-quality-evidence-gate-2026-11-05-refs-440-82-81)
assesses `feat/controlled-lifecycle-integration-81` `cd271cfa` separately from
the governance target and main, with a light core test observation (183 tests,
exit 0, no SQL Server); local draft pending coordinator consumption; no
approval, closure or criterion tick is implied.
For the lifecycle parent capacity booking gate (#82, PR 1229), the
[eleventh stabilization checkpoint](../architecture/cutover-evidence-pack.md#eleventh-stabilization-checkpoint-lifecycle-parent-capacity-booking-gate-2026-11-06-refs-440-82-81)
assesses `feat/controlled-lifecycle-integration-81` `af891a5c` separately from
the governance target and main, with a light core test observation (193 tests,
exit 0, no SQL Server); local candidate pending coordinator consumption; no
approval, closure or criterion tick is implied.
For the ranking archive helper hard-link and staging-cleanup contract (#1231
under #79), the
[twelfth stabilization checkpoint](../architecture/cutover-evidence-pack.md#twelfth-stabilization-checkpoint-archive-helper-filesystem-contract-2026-11-06-refs-440-79-1231)
records the unmerged candidate separately from the governance target and main,
with a HOLD on #79 archive delivery and #73 expansion; no test was run, no
filesystem is approved, and no approval, closure or criterion tick is implied.
Correction 1 of that record reclassifies one evidence row and adds a
document-qualified traceability table; the hard-link disposition stays blocked
because the owner was unavailable.
For the finance parent history export (#1233 under #96 and #93), the
[thirteenth stabilization checkpoint](../architecture/cutover-evidence-pack.md#thirteenth-stabilization-checkpoint-finance-parent-history-export-2026-11-06-refs-440-96-93)
records the finance source, governance target and main as separate pins with a
HOLD on #93 and #96 closure; no test was run and no approval, closure or
criterion tick is implied. Correction 1 splits the observed disk from the
supplied admission and qualifies the original chronology.
For the proposed #144 background-dispatch safeguards, the
[fourteenth stabilization checkpoint](../architecture/cutover-evidence-pack.md#fourteenth-stabilization-checkpoint-queue-dispatch-permit-protocol-2026-11-06-refs-440-144-107-118-122)
separates main from the unmerged candidate queue slice, corrects the
candidate's ADR anchors, lists seven design gaps and two open decisions, and
recommends FIX with #144 implementation held; no code ran and no approval,
closure or tick is implied. Correction 1 qualifies the r8 chronology (Plan and
Details were parallel, not serial) and records the local, unpublished parent
136 ref at main; second-route authority stays unresolved.
Correction 2 qualifies correction 1 (its Plan and Details overlapped, and its
heading count was not a pack-wide uniqueness pass) and records the owner's
later approval of the Application-only AgentsWorker second permit route; that
is not a live grant, ADR acceptance or operator decision, and the operator
disposition and seven design gaps stay open.
A dated current-status subsection of the fourteenth checkpoint records the
later Finance-role reconciliation code approval (issue 144 comment
`6685915140`, not a live grant or protocol acceptance), the draft R9 design
with its Revise outcome and the correction 2 locator clarification. The
[fifteenth](../architecture/cutover-evidence-pack.md#fifteenth-stabilization-checkpoint-finance-parent-integration-2026-11-06-refs-440-96-93)
and [sixteenth](../architecture/cutover-evidence-pack.md#sixteenth-stabilization-checkpoint-sensor-parent-integration-2026-11-06-refs-440-184-185-188-110)
stabilization checkpoints record the finance parent `4642b55f` and sensor
parent `9476dc96` statuses with source-qualified historical child receipts;
neither is a receipt for the parent, main acceptance or an approval.
A later [provenance qualification](../architecture/cutover-evidence-pack.md#provenance-qualifications-2026-11-06-post-integration-correction-1)
corrects the batch time labels and the scope of "no runtime defect".

The [seventeenth stabilization checkpoint](../architecture/cutover-evidence-pack.md#seventeenth-stabilization-checkpoint-queue-dispatch-r10-design-2026-11-06-refs-440-144-107-118-122)
records the finished #144 R10 dispatch design (`1e192099`) as an unapproved
DRAFT proposal with an independent read assessment, the observed topology of
`feat/infra-hosting-integration-136` (local label at main `bb3a3b03`, no remote
branch or pull request) and a CONTINUE-after-acceptance recommendation. It is
not an approval, a runtime result or a closure.

A [retained-evidence verification](../architecture/cutover-evidence-pack.md#retained-evidence-verification-of-the-sixteenth-checkpoint-2026-11-06-refs-440-184-185-188)
qualifies the sixteenth (sensor parent) checkpoint with figures read from the
retained child receipt, SQL logs and image scans: SQL 285 with one skip versus
the separate 68-test supplement, and 42 unfixed findings per image (not
security-clean). It is append-only, adds no runtime result and recommends
CONTINUE for independent lanes and HOLD for closure of #184, #185 and #188.

For the parent topic prepared against main `bb3a3b03`, the
[eighth stabilization checkpoint](../architecture/cutover-evidence-pack.md#eighth-stabilization-checkpoint-integrated-parent-topic-preparation-2026-11-05-refs-123-440-128)
records merge identities, the covered #128 and #440 children, the final scope
and tier recommendation and light local observations; complete parent
validation is pending and no acceptance is implied.
For issue #119, the [map tile provider decision record](../design/map-tile-provider-decision-record.md)
states that no licensed provider is selected, the demo-only OSM scope, the gate
before selection and the standing accessible list requirement. The
[map tile provider options review](./research/ux/map-tile-provider-options.md)
records dated licence, attribution, coverage, cost, processor and privacy
evidence for the public OSM server, Azure Maps, OS Maps API, MapTiler and
self-hosted tiles, and what cannot yet be verified. Vendor statements carry
evidence-status labels: only the OSM tile policy and Azure Maps pricing page
were re-read, the rest is draft, unverified. Its budget wording follows the
[addendum](../case_study_48_addendum.md#revised-owner-budget-decision-2026-10-22)
(USD 700 all-in ceiling, headroom Unknown, earlier USD500 and 535.41 as history). It is a proposal for owner
review, not a provider selection or purchase. The
[screen-reader protocol and unmet gate](./research/ux/wcag-conformance-baseline.md#map-list-alternative-screen-reader-check-119)
record that no screen reader was available, so no run is claimed.

For issue #221, the [core incident boundary](../../src/core/README.md#operator-incidents-and-constructed-restart-221)
and [API contract](../../src/api/README.md#incident-and-restart-contract-221)
describe task/version-bound suspension and constructed corrective-test/restart
records. Actual OD-35/RULE-020 restart remains unavailable and persistently
held; synthetic permission fixtures do not establish appointment, approved
thresholds, actual corrective-test acceptance or a human-witnessed drill.
Manual/emergency/statutory hazard routes remain independent. Whole-issue and
live acceptance are not inferred.

For the later owner-selected issue #358 continuation, the
[real temporary synthetic roundtrip](../architecture/cutover-evidence-pack.md#real-temporary-synthetic-preservation-roundtrip-2026-10-19)
and [runbook qualification](../../infra/README.md#real-temporary-synthetic-preservation-2026-10-19)
record successful actual production helper/ARM preservation of a valid KV pair,
resolved synthetic value, unrelated value and unused binding, with terminal
readback and complete exact-owned cleanup. All11 existing workloads remain
unchanged. The baseline was a separately created real temporary resource, not
an originally populated deployed app; original Partial / Residual Review,
profile uncertainty and wider acceptance remain. No zero-runtime/cost claim,
source defect, issue closure or publication approval is inferred.

For issue #358, the [actual existing-resource preflight](../architecture/cutover-evidence-pack.md#existing-resource-preservation-preflight-2026-10-19)
and [runbook boundary](../../infra/README.md#existing-resource-preservation-preflight-2026-10-19)
correct the overbroad image/Graph dependency: the isolated production
reconciliation/ARM configuration operation is independent, but all three
existing ama apps actually have null secrets and zero KV/reference bindings.
No populated baseline exists, so the literal round-trip remains Blocked /
Not run, with zero writes/listSecrets and no new mock-only delivery. The
demo's real profile guard separately refuses unknown/malformed deployment
evidence; labels alone do not pass it. Prior offline evidence remains unchanged.

For issue #360 / PR #459, the
[dated schema correction](research/reports/2026-12-04/tracking-retirement/evidence/research/2026-10-25/remove-synthetic-example-360-research.md#schema-correction-2026-10-28-pr-459-review)
and [runbook](../../infra/README.md#historical-deployment-recipe) distinguish
active-case removal from erasure: the live updatable ledger `cases` table
retains the old body in system-managed history after current-row deletion.
The non-history reference scan does not prove erasure; the audit trigger is a
non-ledger alternative, not extra live-ledger protection.

For issue #360 / PR #416 rubric recovery, the
[post-push visibility and exact-head sequence](../../.github/rubric/README.md#post-push-visibility-and-exact-head-completion)
distinguishes the actual 48-vs-48 deterministic pass from the failed publication
head comparison. Bounded old-source-head visibility retries still require the
exact pushed score commit; failures and genuine movement remain denied.
One legitimate score append must be followed by final-remote-head local gate,
independent assessment and retained hosted checks, without repeated score pushes.
Original research/adverse Review and all live issue360 acceptance blockers remain.

For issue #360 cycle2, the
[private publisher outbound policy](../../infra/README.md#explicit-outbound-restriction-2026-10-19-cycle2)
and [later evidence disposition](../architecture/cutover-evidence-pack.md#later-outbound-source-restriction-2026-10-19-cycle2)
record explicit private-ACR/platform egress followed by outbound denial.
NSGs do not filter package FQDNs or DNS/registry payloads; platform exceptions
remain documented. Package bootstrap is intentionally blocked rather than
allowing broad Internet/Storage traffic. No Azure attempt, allocation,
publication or live/human acceptance is inferred; original evidence is retained.

For issue #137, the [dated pilot capability and quota evidence](../../infra/README.md#read-only-pilot-capability-and-quota-evidence-2026-10-18-refs-137)
records 2026-10-18 management-plane checks and their 2026-10-19 identical-query
reproduction, bound to byte-identical template requests at both recorded bases.
The verified 2026-10-15 owner comment selects pilot `uksouth` and subscription
owner @jmservera only. Empty SQL/Foundry quotas, missing Container Apps
environment-core/zone evidence and failed IoT usage remain explicit unknowns/
blockers, not zero quota or deployment approval. The
[ADR dated delta](../adrs/0002-pilot-readiness-architecture.md#pilot-region-and-capability-evidence-delta-2026-10-18-refs-137)
preserves its historical table. Pilot examples, human review and remaining
authority gates stay unchanged; the issue's remaining criterion stays unticked.

For issue #186, the [shared observation contract and volume reference](./research/iot-sensor-analytics-research-plan.md#shared-observation-contract-and-volume-2026-10-18-refs-186)
documents the unchanged imported 13-field consumer schema, stable-key replay and
three paired observations/home/day. Declared N=1/60,000 gives 3/180,000 records/
day; measured 366-byte public synthetic JSON is one sample, not a maximum or
live traffic/cost claim. Stock 73-character lowercase-hex IDs remain incompatible
with uppercase, 20-character admission; downstream #187/#188 require a separately reviewed
compatibility decision. No source, transport or approval change is implied.
As of 2026-11-06 (Refs #188) that 13-field baseline is the indoor branch only: the
consumer also validates the separately closed 16-field synthetic-weather
`live-sim-reading-v1` envelope, an outdoor input that is not indoor evidence,
authenticated provenance or calibrated continuity (see the
[dated current-use note](./research/iot-sensor-analytics-research-plan.md#authority-and-required-observation-fields)).

For issue #110, the [core offline sensor contract](../../src/core/README.md#constructed-offline-sensor-consumer-110)
and [finite API adapter](../../src/api/README.md#finite-offline-sensor-ingestion-110)
document constructed observations-only SQL processing, independent exercise
controls, stable-key append and owned restricted DQ. Local SQLite/SQL Server
engineering evidence is not live Hub identity/transport, Azure/real AI
application acceptance. The
[ADR 0003 status reconciliation](../adrs/0003-journey-derived-capabilities-runtime-fit.md#status)
records the existing 2026-10-15 owner acceptance with Basic IoT Hub amendment
for the exercise, excluding cloud-to-device messages, twins and device
management. Remaining operational/human gates are not implied; whole issue remains open.
The same contract records retained reading/witness validation and bounded
partial-batch refusal, while historical exact replay survives withdrawn current
exercise authority. These are local engineering safeguards, not live acceptance.

For issue #126, the [constructed RAI evidence register](../../src/core/README.md#constructed-rai-evidence-claims-2026-10-18-126)
and [API contract](../../src/api/README.md#constructed-rai-evidence-register-api-126)
record append-only unverified claims for all 22 open baseline checks, with exact
declared source/task/release comparison, explicit unknowns and current registered
manager provenance. On 2026-11-15, `governance_view` and `rai_evidence` also
enforce explicit separation of pending PRD quality review and unsigned PRD
`0.21.0` owner acceptance from `0.14.0` planning-only report acceptance and
22/22 claim disposition counts, expose `affected_dispatch` (`DISABLED until
appropriate evidence and qualified approvals exist`) alongside blocked
`live_use`, and bind `conditional_eu_assurance` (`Applies only after qualified
applicability review`) on `EU-COND-01`, `EU-COND-02` and `EU-COND-04`. Local
source/HTTP/disposable SQL/non-root image evidence is not a qualified
assessment, OD-36 DPIA/lawful-basis approval, human/budget-owner sign-off,
closure or live-use acceptance. The [dated addendum note](../case_study_48_addendum.md#constructed-rai-evidence-register-engineering-2026-10-18),
[PRD RAI engineering note](../prds/zava-forward-retrofit-programme-demonstrator.md#constructed-finding-evidence-engineering-2026-10-18-126)
and [ADR 0002 note](../adrs/0002-pilot-readiness-architecture.md#finding-evidence-register-engineering-2026-10-18-126)
preserve historical versions, negative/insufficient outcomes and separate real
AI/SQL/Azure gates.

For issue #153, the [chat and alert-panel copy audit](./research/ux/content-standard.md#chat-and-alert-panel-audit-extension-2026-10-18-153)
extends the existing seven-file lexical guard to chat, including snapshot/envelope
wording and recorded-time labels. Safety restart authority, exact AI labelling
and verbatim sources remain distinct. This is partial synthetic engineering
coverage, not universal error coverage, comprehension or named resident review.

For #153/#154, the [2026-10-27 content inventory and residual messages](./research/ux/content-standard.md#dated-surface-and-message-audit-2026-10-27-153154)
and [six resident task designs with representative briefing rules](./research/ux/customer-journeys/residents.md#resident-and-representative-task-designs-2026-10-27-154)
add text wireframes, accessible non-digital alternatives, safe-contact and
task/date-limited authority, offer/confirmation and separate remedy states.
The lexical guard now includes staff time capture. Juan Manuel Servera was
appointed wording reviewer on 2026-10-15; completed exact-text review and actual
resident/representative usability/AT acceptance remain Not run. No portal,
live contact, operational authority or whole-issue closure is delivered.
The [2026-11-19 demo re-check](./research/ux/issue-153-live-named-review-2026-11-19.md)
records the per-criterion status: the named human wording review is the only unticked
criterion and needs the appointed reviewer.
The [2026-11-23 re-check for #2132](./research/ux/issue-2132-live-named-review-2026-11-23.md)
reaches the same conclusion for the split-out criterion.
A 2026-11-06 slice rewords the two document-retention refusals in
`doc_controls.py` (legal hold; not yet due) and records the open question of who
decides that a real hold has ended; see the
[content standard, slice 4](./research/ux/content-standard.md).

For issue #172, the [chat fixture isolation boundary](./research/retrofit-synthetic-data/data-dictionary.md#resource-specific-isolation-coverage-2026-10-18-172)
distinguishes 22 personas/eleven perspectives from current eligible thread owners
(14 users/seven perspectives). Explicit both-contractor read/list/search denial
fixtures have valid active staff-owned targets; they are not runtime enforcement.
The baseline was not failing, and SN-08 remains partial with actual scope/volume
approval unverified. ADR 0004 is accepted, while OD-45 to OD-49 remain open.

For issue #87, the [appointment engineering boundary](./research/ux/customer-journeys/residents.md#appointment-control-engineering-boundary-2026-10-18-87)
records explicit offer/agreement controls, independent visit-fact counts and the
source-authorized record-only human home-case closure/reset boundary with retained
history and outstanding resident commitments. Provisional exercise
thresholds and local engineering evidence are not live policy approval.
Correction ONE implements the original seven findings for pre-header committed
responses, existing-role privacy, active-count configuration, competence text,
ended state, selected slots and protected manual drafts. Original Review
Not accepted remains unchanged; implementation evidence is not independent
acceptance.

Issue #87 correction TWO refreshes only the public fixture SHA-256 in the
[existing scenario manifest](./research/retrofit-synthetic-data/scenario-manifest.json)
after the supplied appointment fixture changed. Its offline scope, unavailable
full journeys and pending owner approval remain unchanged; a digest refresh does
not establish application acceptance.

For issue #88, the [resident criterion audit](./research/ux/customer-journeys/residents.md#responsibility-owned-response-clock-correction-2026-10-17)
also records the final authorized responsibility-clock correction: shared service/
redress identity never lets a non-owning reassignment alter status owner/date.
Existing resident routing below remains unchanged.

For issue #220, the [affected-person challenge boundary](./research/ux/customer-journeys/residents.md#affected-person-challenge-engineering-boundary-2026-10-19-220)
records supplied digital/non-digital challenges against retained priority
proposal/source/policy versions, current human ownership and selective stale
reviews. Creation-time citation snapshots are not universal document versions.
Bounded history controls and exact reference entry restore access to targets,
open resolution actions and resolved explanations beyond the newest 50 records.
Subsequent bounded PR corrections protect post-write navigation and current
dual-entitlement references, bound correction lookups and preserve denial audit;
case detail also denies cached readers after registered downgrade/removal.
An indexed derived correction flag removes the full-case JSON writer scan in
bounded native generated60,000-case measurements; operational/dense-load
acceptance remains unproven. The latest reported off-page draft duplicate-form
defect is unresolved outside that backend correction scope.
Other assistants/forms, whole-system AC-071 and qualified/resident acceptance
remain open; no new legal or redress authority is inferred.

1. Read this index first and pick the rows in
   [Task Routing](#task-routing) that match the task.
2. Read the [Project Memory](./memory.md) for owner context and preferences.
3. Open only the files the task needs. Large regulatory snapshots should be
   searched for the relevant provision, not read end to end.
4. Cite the file, section and date for every material claim, and follow the
   evidence rules in the [Regulatory Source Register](./regulatory/README.md).
5. When the work produces a durable finding, integrate it into the right
   document, update this index and add an entry to the
   [Knowledge Base Log](./log.md).

## Layers

| Layer | Location | Owner and change rule |
| --- | --- | --- |
| Schema | [copilot-instructions.md](../../.github/copilot-instructions.md) | Repository conventions for agents. Change only when the working method changes |
| Index | This file | Updated whenever a knowledge base file is added, moved, retired or materially changed |
| Sources | [regulatory/](./regulatory/) | Dated official snapshots. Immutable; a newer retrieval is recorded as a reviewed update |
| Syntheses | [research/](./research/) | Agent-maintained research with citations. Integrate new findings in place |
| Method | [method/](./method/) | AMA training material and reusable working prompts |
| Resources | [resources/](./resources/) | Curated pointers to internal and external resources, with retrieved findings and access notes |
| Memory | [memory.md](./memory.md) | Owner-curated notes. Agents update it only when the owner asks |
| Log | [log.md](./log.md) | Append-only record of ingests, restructures and lint passes |
| Project documents | [docs/](../) outside this folder | Problem specification and deliverables, governed by the repository instructions |

## Task Routing

For scientific-paper writing, revision or assisted review, use
[AMA Scientific Paper Writer and Reviewer](../../.github/agents/ama-scientific-paper-writer-reviewer.agent.md)
and [Scientific Paper Writing and Review](./method/scientific-paper-writing-and-review.md).
The agent separates editing from read-only review and labels generic guidance
when actual venue requirements or scientific evidence cannot be verified.
For owner-voice revisions it loads
[ama-author-voice](../../.github/skills/ama-author-voice/SKILL.md), which owns
the blog-based voice profile, marked-first revision and whole-document
reader-context/storytelling checks. Voice guidance cannot change evidence
or widen edit and publication authority.

The new #360 bounded RG loop records [actual publisher capacity refusals](../../infra/README.md#bounded-private-publisher-capacity-attempt-2026-10-19-refs-360)
and the [dated acceptance delta](../architecture/cutover-evidence-pack.md#bounded-rg-publication-continuation-2026-10-19).
Owner RG-resource authority is resolved, but unrestricted SKU GET/quota did
not predict successful B2als_v2 or D2as_v5 provider preflight. No allocation,
grant, image publication/pin or cloud deletion occurred; current direct routes
remain403 and all backing private. The tested VM allocation template is
capacity-blocked, not a working publisher. #349 tenant/browser/role/SQL/AI and
#358 live secret round-trip remain separate; #360d/e and retirement stay unmet.
Prior adverse/historical evidence is preserved, not re-adjudicated.

For issue #360, the [authenticated roster result transport design](../../infra/README.md#authenticated-roster-result-transport-design-2026-10-20-refs-360)
and [evidence-pack entry](../architecture/cutover-evidence-pack.md#authenticated-roster-transport-design-2026-10-20)
propose a documented ARM tag relay with five decisions needed and a tenant-administrator
checklist. Design for review only: no execution, retry, parser relaxation or
cloud change; whole #360 c, d, e stay unproved.

The 2026-10-22 [private Blob result transport](../../infra/README.md#private-blob-result-transport-2026-10-22-refs-360)
supersedes that tag relay under owner decisions DN1 to DN5: offline
implementation and fake-client tests only; live routing, deployment, role
grants and spend are NOT RUN, and whole #360 c, d, e stay unproved.

The #360 profile-evidence continuation integrates merged quality #387 on main
3f544fb9 with the exact original infra source/test patch and original critique/
Review retained. Only the append-only log conflicted; upstream routes and all
quality/assistant/recovery sources remain unchanged. Fresh 200 setup/staff/auth
tests pass; live credential/private-publisher 403 and tenant/browser/SQL/AI gates
remain unmet. Ordinary hosted checks are reported separately, not presumed green.

Coordinator correction ONE for #360 addresses two Medium findings on exact
9561938a: structurally validated case-insensitive ARM identity and fail-closed
supported template schema/language/resource envelopes. Both independent repros
failed first; 206 setup/staff/auth tests pass after correction. Original critique
and single Review remain unchanged; conservative nested-contract refusal is
documented. External corrected-head acceptance remains coordinator-owned.

The #85 topic integrates merged #95 and #385 on main
2b24456863c0a8f39d47a73e22daeff3875cc825. Its entire production/test patch
is byte-identical across bases; fresh SQLite/manifest checks supplement
historical actual SQL correction evidence. No duplicate grant fix, fixture
change or authority promotion; independent final-head closure remains open.

Merged PR #375 is retained at main e065ecd2. Its historical credential
review/correction evidence is not re-adjudicated here. The #360 API and
subsequently explicitly approved relay IAM follow-up changes only scoped
permission status, not acceptance of staff setup or human live prerequisites.

The #78 topic integrates merged #97 on main92d4f89 with both task routes and
knowledge histories retained. Correction TWO implements required explicit
upload/offer/accept source/version/reason and exact change events; final-head
independent reassessment remains required. Actual schema authority is a
separate human prerequisite, not a reason to leave provenance unimplemented.

Issue #91 now integrates merged #85/PR388 on main
1a05dfb8a4c4d9992d72a57228ce15123e9bcf2c, retaining merged #95 and PR385.
All task routes/full knowledge histories and both post-COMMIT caller controls
are preserved. No production patch change; two test-only integration assertions
are explained in the [latest integration log](./log.md#2026-10-17-integration--91-preserves-merged-hazard-commit-boundary-controls).
Fresh combined checks: 243 local run/241 pass/two existing skips, actual local
SQL Server 99 run/98 pass/one JSON-only skip. Original #91 Review Not accepted
and correction evidence remain distinct; coordinator final-head judgment and
external review 42ce6748 remain separate from this integration evidence.

Subsequent coordinator correction TWO fixes the downstream quality assistant's
current-version selection without changing persistence: Superseded history is
excluded, current evidence version binds proposal staleness, duplicate active/
pending/unknown evidence remains a gap. Exact full core CI discovery passed
751 of 788 (37 existing skips), focused assistant/recovery selection passed
156 of 206 (50 opt-in/JSON-only skips). See the
[correction log](./log.md#2026-10-17-correction--91-current-version-quality-assistant-evidence);
external final-head judgment remains separate, original adverse Reviews retained.

The #88 topic now integrates partial progress PR #390 on pinned main
226702779e57e490cb10dc06ab014760c7d8a761. Documentation-only conflicts
retain both routes/contracts; exact own src patch parity and fresh140-test
report/resident/handoff/negative-writer checks preserve precise UTC source-order
reporting and independent remedy clocks. Prior real SQL/browser/image receipts
remain historical, not newly run. No full event capture or independent Pass.

The subsequent #88 rebase onto setup-fix PR #391/main74617981 retains
the entire src tree unchanged and exact upstream setup classifier/guard tests.
Only the log append conflicted; all routes/history retained. Fresh focused
resident core/API checks:65run,63pass,two existing skips; no repeated SQL/image
or infra acceptance claimed.

| Task | Start with | Then consult |
| --- | --- | --- |
| Inspect coordinator heatmap, observed funnel and record/map parity (#101) | [Shared read-only population contract](../../src/core/README.md#read-only-coordinator-populations-101) and [existing-workbench coordinator mode](../../src/api/README.md#coordinator-heatmap-and-lifecycle-funnel-101) | [Dated programme boundary](./research/ux/customer-journeys/programme.md#coordinator-population-and-observed-funnel-boundary-2026-10-17-101): current denominator versus metric selection, timestamped partial entries/exits/returns/reopens, stopped work, draft priority and explicit missing coordinates/history. Original Review Defects found retained byte-exact; correction ONE resolves RV-001 mixed-case email lookup with failing-first JSON/SQLite, real browser and rebuilt-image evidence, not independent acceptance or a second Review. No fabricated lifecycle exclusions, conversion or completion; no Store/document/provenance writer changes. KB index/log overlap with117 requires preserving both histories on later authorized integration; independent coordinator/human/WCAG acceptance remains separate |
| Inspect sensor privacy admission and external exports (#112) | [Core replay and closed-field contract](../../src/core/README.md#sensor-admission-and-external-context-112) | [Dated actual-source synthesis](./research/iot-sensor-analytics-research-plan.md#sensor-privacy-engineering-boundary-2026-10-17-refs-112): exact generated observations only, explicit stock Selection, closed chat context and malformed AI/map refusal. Original Review Not accepted retained; correction ONE closes raw-status and document pre-dispatch ordering with failing-first tests, not a second independent Pass. No sensor-analysis runtime or registered sensor AI purpose; manual detail/static tiles unchanged. OD-43 and #175 source origins remain unverified; no real-use or legal approval |
| Inspect historical progression, declared forecasts and progress exports (#102) | [Core event/unknown contract](../../src/core/README.md#historical-progress-evidence-and-declared-forecasts-102) and [existing report/export mode](../../src/api/README.md#historical-progress-report-and-export-102) | [Dated programme evidence boundary](./research/ux/customer-journeys/programme.md#historical-progress-engineering-boundary-2026-10-17-102): structured return/reopen/handoff clocks, partial coverage, current authorized cohorts, explicit UTC denominators and declared scenario sensitivities. Correction TWO preserves handoff source-version order, legacy precision/as-of unknowns and prospective precise timestamps; integrated quality #387 is retained. No snapshot reconstruction, new AI, accepted-handover actuals or operational validation; independent acceptance remains coordinator-owned |
| Inspect resident-update commitments and separate remedy closure (#88) | [Core record and writer contract](../../src/core/README.md#resident-commitments-and-independent-remedy-clocks-88) and [existing API/panel](../../src/api/README.md#resident-commitments-and-remedy-api-88) | [Dated resident criterion audit](./research/ux/customer-journeys/residents.md#resident-commitment-and-remedy-criterion-audit-2026-10-17-88): complete purpose/current named owner/due/basis, independent response/remedy/defect/charge-query clocks and retained delivery/handover/finance events; explicit legacy Unknown/confirmation, writer-time identity/version checks and truthful committed outcomes. Explicit manager-only versioned service/redress reassignment recovers departed response owners with old/new identity, reason and actor/time history; no remedy cascade. Authorized integration onto merged quality PR387/main 3f544fb9 preserves source patch parity, current-evidence selectors and both committed-outcome handlers; fresh combined SQL/browser receipts are distinguished from original evidence. Local fictional evidence is not messaging, authority, Legal/age-band governance or full PRD/WCAG acceptance. Coordinator final-head acceptance remains separate |
| Inspect supplied consultation records and scoped holds (#92) | [Core record and human-authority boundary](../../src/core/README.md#consultation-records-and-confirmation-holds-92) and [authenticated API](../../src/api/README.md#consultation-record-api-and-unknown-hold-92) | [Owner-directed scope continuation](./research/ux/zava-forward-prototype-profile-review.md#scoped-consultation-hold-owner-direction-2026-10-18-92): ordinary service work no longer inherits blanket unknown-consultation holds; explicit case/package building dependencies and case-wide final-advance controls remain. Supplied decisions stay unverified; genuine let/renew and Legal authority remain unmet. Original research/critique/Review retained byte-exact, separate new full RPI task; no role/mapping, fixture approval or operational activation |
| Inspect grant lifecycle and designated human controls (#95) | [Core scoped exercise-authority contract](../../src/core/README.md#grant-lifecycle-and-human-exercise-designation-95) and [API/application distinction](../../src/api/README.md#grant-and-application-records-95) | [Finance journey criterion audit](./research/ux/customer-journeys/finance.md#grant-lifecycle-acceptance-audit-2026-10-17-95): existing states retained; current registry, exact state/case/route designation, fresh UTC transaction checks, independent identity and GBP evidence. Application confirmation is not award/cash; original GBP 40 million remains unverified. Original Review Not accepted retained; correction ONE restores current legacy preparer lookup with failing-first regressions; coordinator independent closure pending. No real delegation, payments or full PRD pack/export acceptance |
| Check unusable ranking archive paths (#1259) | [Core ranking publication contract](../../src/core/README.md) | [Failing-first evidence](./research/2026-11-18-ranking-archive-unusable-1259-failing-first.md): seven failures on the pre-fix source, all pass on main, per-criterion status. Final-criterion gates (FULL receipt, independent assessment, hosted checks) stay unmet |
| Check unusable ranking archive paths again with retained output (#1259) | [Core ranking publication contract](../../src/core/README.md) | [Live second audit](./research/2026-11-18-ranking-archive-unusable-1259-live-r2.md): raw red-before output and a real-filesystem table; final-criterion gates stay unmet |
| Check unusable ranking archive paths a third time (#1259) | [Core ranking publication contract](../../src/core/README.md) | [Live third audit](./research/2026-11-19-ranking-archive-unusable-1259-live-r3.md): fresh red-before (seven failures) and green output on main; final-criterion gates stay unmet |
| Check unusable ranking archive paths a fourth time (#1259) | [Core ranking publication contract](../../src/core/README.md) | [Live fourth audit](./research/2026-11-21-ranking-archive-unusable-1259-live-r4.md): red (seven failures) and green (110 tests) on main `d2585a4c9`; final-criterion gates stay unmet |
| Check ranking archive ancestor durability criteria (#1258) | [Core ranking publication contract](../../src/core/README.md) | [Criteria proof](./research/2026-11-19-ranking-archive-ancestor-durability-1258-live.md): criteria 1 to 4 proven; FULL receipt and hosted gates unproven |
| Retire the mvp workflows (#202) | [Issue 202 criteria](./research/2026-11-19-issue-202-mvp-workflow-retirement.md) | [Evidence](./research/2026-11-19-issue-202-mvp-workflow-retirement.md): five criteria proven; mvp workflow removal needs FULL tier and is unproven |
| Demo release preparation (#202) | [Release notes](./research/issue-202-release-notes-demo-2026-11-22.md) | [Evidence](./research/issue-202-release-prep-2026-11-22.md) and [checklist](./research/issue-202-release-checklist-2026-11-22.md): notes from 1388 commits since `v0.21.0`, revisions 0000053 and 0000025 Healthy; workflow removal stays unproven |
| Check staged Excel transition thresholds (#80) | [ADR 0001 staged transition](../adrs/0001-azure-architecture.md) | [Criterion check](./research/excel-transition-thresholds-live-80-2026-11-19.md): unproven; owners must set N and targets |
| Check resilient verified release downloads (#1274) | [Installer](../../tools/install-actionlint.py) | [Criteria proof](./research/issue-1274-live-release-download-2026-11-19.md): live exact-version checksum verification and 12 regressions pass; hosted, review and AWF criteria unproven |
| Check staged Excel transition thresholds (#80) | [ADR 0001 staged transition](../adrs/0001-azure-architecture.md) | [Criterion check](./research/excel-transition-thresholds-live-80-2026-11-19.md): unproven; owners must set N and targets |
| Inspect per-measure quality, defects and replacement (#91) | [Core quality and handover contract](../../src/core/README.md#per-measure-quality-and-handover-controls-91) | [Existing API/screen](../../src/api/README.md#per-measure-quality-api-91) and [dated programme journey continuation](./research/ux/customer-journeys/programme.md#quality-control-engineering-continuation-2026-10-17-91): current staff, retained contributor independence, remediation, all-prior same-measure acceptance/handover invalidation and rollback on fictional JSON/SQLite/local SQL Server. Original Review Not accepted retained; authorized correction ONE resolves known legacy historical recorders and committed-refresh exactly-once audit/reload handling. No new contractor writes, risk policy, payment, professional authority or human/Azure/WCAG acceptance |
| Inspect record-only finance matching and independent approval (#94) | [Core finance contract](../../src/core/README.md#record-only-finance-controls-94) and [authenticated API](../../src/api/README.md#record-only-finance-api-94) | [Dated Finance journey audit](./research/ux/customer-journeys/finance.md#exact-finance-control-audit-2026-10-17-94): actual line indices, unknown/ambiguous input refusal, email/code/OID independence and record-only status. Correction TWO quarantines failed SQL audit before recovery reads and preserves original errors/prior audit. Authorized integration of merged #84 / PR #382 on main bbbc924 retains committed document snapshots, stock caller scope and all transaction hooks; 232 local passes/one browser skip and 37 actual local SQL Server passes. External independent closure pending. #93 hierarchy only, no invented #90 dependency. Stale BRD numbering disclosed; no real authority/payment, browser, Azure or full PRD acceptance |
| Inspect evidenced capacity and controlled orders (#90) | [Core authority, source and quota contract](../../src/core/README.md#evidenced-provider-capacity-and-controlled-orders-90) | [Existing API/screen and local replay](../../src/api/README.md#provider-capacity-and-order-api-90) and [dated engineering synthesis](./research/ux/zava-forward-prototype-profile-review.md#provider-capacity-engineering-continuation-2026-10-17-90): exact four controls exercised on fictional JSON/SQLite/local SQL Server; correction ONE requires version at creation, refreshes exact fixture hash and preserves independent safety-booking prerequisites. Coordinator external closure pending; no actual delegation, live supplier order, operational approval or WCAG acceptance |
| Inspect constructed iteration coverage (#103) | [Exact two-criterion audit](./research/retrofit-synthetic-data/README.md#constructed-scenario-manifest-acceptance-audit-2026-10-17-103) | [Existing scenario manifest v0.2.1](./research/retrofit-synthetic-data/scenario-manifest.json) and [core enforcement](../../src/core/README.md#constructed-scenario-manifest-103): all eleven/nine PRD-proposed full journeys explicitly unavailable, partial IA source hashes and exact tiny-fixture defaults retained. Recipe hash refreshed 2026-10-28 for the [briefing browser regression fix](../../src/api/README.md#shared-workbench-information-architecture-152) and #526 retained-tab selectors; fixture/inventory versions and coverage claims unchanged. Correction ONE enforces provisional/proposed source authority with customer/owner approval not established; independent final-head review required. No approved blanket deferrals, new registry/data population, private-stock reads or full FR-035/human/application acceptance |
| Inspect private initializer image publication (Refs #360) | [Actual renewed ACR CLI outcome](../architecture/cutover-evidence-pack.md#renewed-initializer-acr-cli-attempt-2026-10-17) | [Read-only root diagnosis/options](../../infra/README.md#initializer-registry403-read-only-diagnosis-2026-10-17-360): primary record places dbb before isolation, ARM metadata confirms later registry writes; current cpu2 dbc uploaded/downloaded source then failed login403. Likely network isolation, not proven RBAC denial; task-bypass property absent, no named task/pool/ama VM, no guaranteed flag fix. PR385 integrated onto main bbbc924; historical tested source/receipt remains bab4bf3, original Review Residual work, external final-head gate pending. No new build/write in diagnosis, exact image smoke/pin unperformed; d/e UNMET |
| Inspect controlled administrative edits and bulk previews (#78) | [API contract and criterion evidence](../../src/api/README.md#controlled-bulk-preview-api-78) | [Core freshness, provenance and atomicity](../../src/core/README.md#controlled-administrative-bulk-edits-78) and [dated synthesis](./research/ux/zava-forward-prototype-profile-review.md#controlled-bulk-edit-engineering-continuation-2026-10-17-78): RV-001 immutable eligibility retained; correction TWO implements RV-002 explicit upload/offer/accept source/version/reason, exact old/new events and required UI/API callers. Final-head independent review pending; no approval/ownership bypass, live SQL Server or human/WCAG acceptance |
| Inspect scoped initializer API and approved relay permissions (Refs #360) | [Approved relay delta](../architecture/cutover-evidence-pack.md#approved-existing-job-relay-delta-2026-10-17) and [original API receipt](../architecture/cutover-evidence-pack.md#scoped-initializer-iam-activation-2026-10-17) | [Exact relay runbook/IDs/actions](../../infra/README.md#approved-existing-job-relay-delta-2026-10-17-360): new explicit owner approval, unchanged reviewed includeResultRelay=true, two relay Creates plus independently proven API no-op, successful apply and separate actions/job-scope/principal readback. No tag payload test, job configuration/run or broader grant. API/AcrPull preserved. Private publisher and genuine tenant/browser/SQL/AI remain unproven; d/e UNMET |
| Audit credential expiry and KV-reference preservation (Refs #358) | [Offline preservation acceptance audit](../architecture/cutover-evidence-pack.md#credential-preservation-offline-follow-up-2026-10-17) | [Setup runbook](../../infra/README.md#post-deployment-api-authentication-initialization): generated/legacy expiry, reconciled KV URL/identity and app values, pending-reference recovery and seven killed mutations; 313 offline infra tests, unchanged legacy delegate. Actual non-production round-trip remains UNMET; #360 owns broader setup/job readiness |
| Inspect queue signal definitions, scope and reset (#77) | [API behavior and offline boundary](../../src/api/README.md#queue-signal-completion-77-2026-10-17) | [Dated UX continuation](./research/ux/zava-forward-prototype-profile-review.md#queue-signal-engineering-continuation-2026-10-17-77): six queue/five Show only definitions, authenticated stage scope, versioned reset and own-case rationale/reviewers; no role simulator, operational approval or live-platform acceptance |
| Resume single-command demo authentication (Refs #360) | [Automatic setup runbook](../../infra/README.md#post-deployment-api-authentication-initialization) and [in-VNet staff step](../../infra/README.md#in-vnet-sql-staff-step-refs-360) | 2026-10-17 profile follow-up resolves exact resource-bound exported template contracts: neutral app staging adds no profile; omitted real production defaults, malformed/unknown/conflicting evidence and failed reads still refuse. Supplied live shape reproduced failing-before/passing-after offline; no live setup or Azure changes. Prior compatibility fix recognizes unique explicit direct-ingress plus legacy workload API tags, preserves exact old override and refuses mixed direct ambiguity. Check/dry-run/list-staff prohibit cloud job/secret transport even on fallback; private-host verification may remain incomplete. [Current laptop/migration audit](../architecture/cutover-evidence-pack.md#laptop-setup-and-restricted-migration-readiness-2026-10-17): encrypted ARM-tag results, secureString ARM Key Vault handoff, no private console prerequisite or app fallback. Verified restricted replacement returns 403; old stack and six private services preserved. [Concrete publisher/IAM evidence](../../infra/README.md#private-publication-blocker-evidence-2026-10-17-pr-375-continuation) and current ACR diagnosis above distinguish historical failures/authority from renewed CLI results. #374 expiry/inventory/pending-handoff/legacy source/tests preserved. PR #375 app-backed reuse guard retained. Live credentials, initializer publication 403 and tenant/browser/SQL/AI acceptance remain unmet |
| Inspect form schema registry and candidate lineage (Refs #97) | [Core collection contract](../../src/core/README.md#form-schema-registry-and-candidate-staging-97) | [Schema/candidate API](../../src/api/README.md#form-schema-and-candidate-api-97): immutable unapproved versions, source hash/version/locator, exact text/CSV verification, unverified imported OCR lineage and owned manual recovery. No actual template authority, approved preparation, live extraction or #98 review/pack/staleness acceptance |
| Review the fictional form template and Finance decision fields (Refs #97) | [Fictional form review guide](./research/retrofit-synthetic-data/form-review-pack-97.md) | Fictional versioned template over the existing schema contract with field authority, evidence, freshness, lineage, proposed role separation and stale propagation, and fourteen unresolved Finance authority/binding decisions; registered as `DS-FICT-FORM-REVIEW-PACK`. Not an approved template, no submission or payment; criterion 1 stays unmet |
| Audit synthetic dictionary, privacy patterns and provenance (Refs #175) | [Dataset dictionary and criterion audit](./research/retrofit-synthetic-data/data-dictionary.md#issue-175-acceptance-audit-2026-10-16) | [Offline core checker](../../src/core/README.md#offline-provenance-and-privacy-audit-175) and [chat fixture regression](../../src/agents/README.md#generated-chat-provenance-175): current sensor/scale/fabric/chat coverage, public-only scans and rehashed mutations. Licence terms for the three historic external sources are confirmed (2026-11-01), their retrieval dates are recorded and the boundaries OS copyright year is 2026 by owner decision (2026-11-03), to confirm before external use, so strict audit passes; no universal PII guarantee, private-data attestation or operational approval |
| Preserve seeded staff behavior (Refs #360) | [Automatic setup runbook](../../infra/README.md#post-deployment-api-authentication-initialization) | [Historical roster acceptance audit](../architecture/cutover-evidence-pack.md#automatic-demo-roster-follow-up-2026-10-16): production-refusing seeded assignment, first ProgrammeManager admin, mailbox-purpose eligibility and private persisted roster. Restore existing roster for bound SQL; never reuse people. Transport now follows the current laptop audit above. Graph/mailbox, tenant/browser/SQL and human acceptance remain unmet |
| Implement the direct HTTPS synthetic-demo entry (Refs #360) | [Direct demo migration proposal](../../infra/README.md#direct-demo-ingress-migration-proposal-2026-10-16-360) | [Current criterion audit](../architecture/cutover-evidence-pack.md#laptop-setup-and-restricted-migration-readiness-2026-10-17), [ADR decision](../adrs/0001-azure-architecture.md#direct-synthetic-demo-entry-decision-2026-10-16): owner-approved additive API/auth staged with deny-all in existing external environment; no public exposure or retirement. d/e remain unmet pending genuine sign-in/roles/SQL/AI and later reviewed retirement. Historical Front Door proof is not direct-demo acceptance |
| Restore public src browser entry and audit MVP parity (#344) | [Public browser restoration](../architecture/cutover-evidence-pack.md#public-browser-restoration-2026-10-16) | [Additive private-origin edge recipe](../../infra/README.md#public-browser-continuation-2026-10-16-344), [review continuation](../architecture/cutover-evidence-pack.md#pr-352-review-continuation-2026-10-16), [complete feature/asset audit](../architecture/mvp-to-src-parity-matrix.md#public-deployment-feature-audit-2026-10-16) and [sanitized JSON](../architecture/cutover-azure-evidence.json): UUID prerequisite guard and delegated setup CLI; auth preservation limited to read-visible references. Native API 401 is User-Agent-sensitive; browser JSON API 302 remains #350. Real-user sign-in Blocked (#349), full deployed feature acceptance/configuration gaps filed (#350); no cut-over sign-off or tenant approval inferred |
| Review cut-over evidence and owner gates (#200/#201) | [Cut-over evidence pack](../architecture/cutover-evidence-pack.md) | [Current row reconciliation](../architecture/cutover-parity-audit.tsv), [reference inventory](../architecture/cutover-reference-inventory.tsv) and [sanitized Azure evidence](../architecture/cutover-azure-evidence.json): private ama bootstrap/source-image rollout, health 200, protected API 401, in-VNet SQL initialization/API-MI seedless reload and restart persistence passed on one fictional case. Tenant staff/authorized HTTP remain Blocked; no private-data attestation, legacy deletion or owner sign-off. [2026-10-21 soak and acceptance-criteria preparation](../architecture/cutover-evidence-pack.md#soak-and-cut-over-evidence-preparation-2026-10-21): all 11 criteria remain UNMET, soak specification and decisions D1 to D16 are proposals pending the owner, no soak has started |
| Review the post-1504 home-scope checkpoint (#440, #74) | [Post-1504 section](../architecture/cutover-evidence-pack.md#post-1504-merged-main-home-scope-checkpoint-2026-11-13-refs-440-74) | Draft, documentation only, main `33c261a63` tree equal to the frozen head; inherited source observations only, merged-head hosted checks running or absent, requirement-ID mapping unknown; no tick, closure or approval |
| Review issue 74 home and building separation evidence (#74, #440) | [Issue 74 integration section](../architecture/cutover-evidence-pack.md#issue-74-home-and-building-separation-evidence-integration-2026-11-13-refs-74-440) | Draft, documentation only, source `6f2918011`: 8 core and 6 API named unit tests, the home-case browser check 24 PASS lines (1 server + 23 browser and axe, ZF-2 and ZF-3 only) and one one-off building-route observation, kept as separate instruments and never summed. Original issue 74 RPI files and the independent REVISE review preserved; the unit-failure record is corrected (core missing package; API files wrong selector, attempt count unclaimed); G5 applicability, null funding shown as no, outcome definition, assistive technology and human acceptance and the unknown source-history budget stay open; no tick, closure or acceptance |
| Review the qualified role-screen evidence record (#149, #231, #232, #151) | [Role-screen section](../architecture/cutover-evidence-pack.md#qualified-role-screen-evidence-record-2026-11-13-refs-149-231-232-151-440) | Draft, documentation only, base `347962dac`; #231 static review and #232 original and recovery observations with adverse verdicts kept; origin, resource and test-coverage limits; WCAG, human and AT gates unmet; issues stay open and unticked |
| Review the qualified local chat validation observation (#891) | [Chat validation section](../architecture/cutover-evidence-pack.md#qualified-local-chat-validation-observation-2026-11-13-refs-891) | Draft, documentation only; original 36 of 37 failure (exit 1) and later 37 of 37 recovery (exit 0) after the editable install, both kept; local environment observation, not provider, Azure, UI or AI acceptance; #891 open and unticked |
| Review the Wave-1045 multi-surface local demo verification (#440, #134, #107, #521, #136, #1288, #225, #226, #227, #229, #230) | [Wave-1045 section](../architecture/cutover-evidence-pack.md#wave-1045-multi-surface-local-demo-verification-2026-11-13-refs-440) | Draft, documentation only; eight child records integrated byte-identically; MSSQL skips, deferred #521 API tests, #136 minimal-venv infra timeout (400 s, exit 124, `test_bicep_policy` unverified) and 49 failures / 31 errors (exit 1; full-deps rerun deferred to Wave 2), unexercised #229/#230 renderers and UX advisories kept; no acceptance, tick or closure |
| Review the post-1507 metadata-provenance checkpoint (#440, #176) | [Post-1507 section](../architecture/cutover-evidence-pack.md#post-1507-metadata-provenance-checkpoint-2026-11-13-refs-440-176) | Draft, documentation only, main `5cedff3f4` tree equal to source `294da8ee0`; historical source-qualified validation kept apart from static identity; legacy fixtures stay Unknown; #176 criterion unticked, no refresh, closure or approval |
| Review the Waves 1105 and 1143 multi-package local demo verification (#440, #521, #136, #107, #229, #165, #164, #441, #115, #80, #79, #216, #96) | [Waves 1105 and 1143 section](../architecture/cutover-evidence-pack.md#waves-1105-and-1143-multi-package-local-demo-verification-2026-11-13-refs-440) | Draft, documentation only; 14 child records integrated byte-identically (112 files); skips (including 163 in #79 and 36 in #96), MSSQL and Chromium exclusions, the #107 `src/` edit HELD, #229/#230 range-end `disabled` gap and open human gates kept; no acceptance, tick or closure |
| Review the Wave-1222 epic and tooling local verification (#440, #441, #203, #89, #218, #123, #113, #531, #435, #470) | [Wave-1222 section](../architecture/cutover-evidence-pack.md#wave-1222-epic-and-tooling-local-verification-2026-11-13-refs-440) | Draft, documentation only; 7 child records integrated byte-identically (48 files); skips, the `azure` import gaps, the Playwright exclusion and the #435 failures (three stale derivatives, one `build_assets.py`) kept; no acceptance, tick or closure |
| Review the demo feature-wave stabilization checkpoint (#440, #1288, #184, #432, #144, #133, #435, #216) | [Demo feature-wave section](../architecture/cutover-evidence-pack.md#demo-feature-wave-stabilization-checkpoint-2026-11-13-refs-440-1288-184-432-144-133-435-216) | Draft, documentation only, main `34b11967b` tree `dfe71a6354`; PRs 1514 to 1527 qualified as recorded not rerun, BRD draft, PRD in-review and ADR 0007 Proposed are not approval; open PRs 1517 and 1521 and the #131 tenure decision gate the Azure demo sync; CONTINUE, epic closures held |
| Build, test or deploy the migrated source images (#200) | [Source projects and CI cut-over](../../src/README.md#ci) | [Private cut-over proof](../../infra/README.md#private-cut-over-proof-2026-10-16): remote src builds, explicit private development switch, environment-only staging, MI initialization and opt-in bearer-only ingress; deployed synthetic infrastructure proof is separate from blocked staff/authorized HTTP, private backup and owner retirement gates |
| Understand the customer and the sector | [Housing Association Primer](./research/sector/housing-association-primer.md) | [Company Profile Research](./research/company/company-profile-research.md) |
| Start or resume any project work | [Original Case Study 48](../case_study_48_original.md) and [Case Study 48 Addendum](../case_study_48_addendum.md) | [Project Memory](./memory.md) |
| Answer as a Zava North Homes role | [Company Profile Research](./research/company/company-profile-research.md) | The matching `company-*` agent in [.github/agents/](../../.github/agents/) |
| Estimate Zava North Homes' tenure, leasehold, resident or financial scale | [Modelled Customer Profile](./research/company/company-profile-research.md#modelled-customer-profile) in Company Profile Research | [Housing Association Primer](./research/sector/housing-association-primer.md) |
| Quote a benchmark, cost or sector statistic | [UK Social Housing Baseline Research](./research/sector/uk-social-housing-baseline-research.md) and [Retrofit, Damp and Mould Statistics Report](./research/sector/uk-social-housing-retrofit-damp-stats-report.md) (as at 2026-10-23) | [UK Social Housing Baseline Source Register](./research/sector/uk-social-housing-baseline-source-register.md); [recovered council cost workings](./resources/ai-tokenomics.md#recovered-council-comparison-2026-10-24) retain USD 0.44 planned-home inference, GBP 6,082 works and conditional GBP 3,041 grant with assumptions, not verified pricing, full TCO or an award |
| Make a regulatory, legal or funding claim | [Regulatory Source Register](./regulatory/README.md) | The snapshot for the topic under [regulatory/](./regulatory/) |
| Understand the regulatory assistant owner decision (Refs #209) | [ADR 0005 acceptance and authority](../adrs/0005-regulatory-compliance-assistant.md#owner-decision-acceptance-and-authority-2026-10-16) | Accepted for synthetic development only on 2026-10-16; Juan Manuel Servera is the exercise Legal, Compliance and DPO owner. Real owners and binding grant/contract/lease sources remain unverified; chat must prove value over deterministic cards with provision links. Search and monitoring costs remain unknown |
| Inspect regulatory evaluation gates (#216) | [Per-check results and acceptance audit](../../src/agents/README.md#regulatory-evaluation-gates-216) | Provisional citation/refusal targets, critical hazard omissions, generated 60,000-home stateless baseline and [read-only cadence labels](../../src/core/README.md#read-only-source-cadence-labels-216). [Integrated whole-suite evidence](../../src/agents/README.md#integrated-full-suite-correction-evidence-2026-10-16) separates passes/skips and empty/unavailable-law-store unknown states. No overall pass; no staff comparison means cards-only ship recommendation. Owner agreement, held-out grading, staff precision/acknowledgement/comprehension and continuing-stock/Azure evidence remain unmet |
| Inspect versioned rule-card approval and source-change holds (#211) | [Rule-card API and authority boundary](../../src/api/README.md#rule-card-approval-api-211) | [Core lifecycle and atomic source reviews](../../src/core/README.md#rule-cards-adr-0005-phase-2): retained exercise versions, distinct trusted author/owner capabilities and owner hold; seeds stay unapproved, source changes never overwrite cards. Tenant assignments, live platform checks, legal approval and UI remain open |
| Inspect deterministic checks and role-scoped step alerts (#212) | [Core bounded contracts and schedule](../../src/core/README.md#deterministic-checks-and-alerts-212) | [Alert API and outage boundary](../../src/api/README.md#deterministic-step-alert-api-212): immutable owner-approved executable contracts, SQL checks/checkpoints, home grouping, clock/harm ranking, attention limits and retained owner dispositions. Issue #329 pins exact source-gating labels and cross-case/episode 24-hour attention limits with mutation evidence; runtime unchanged. No seed approvals, inferred clocks, resident messages or hold release. Step UI, hosted timer, legal/staff/live-platform and continuing-stock acceptance remain unmet |
| Inspect regulatory alert and home chat UX (#215) | [Audience patterns and criterion audit](../../src/api/README.md#regulatory-alert-and-home-chat-ux-215) | Existing scoped alerts outside optional chat, structured cited lookup and explicit doubt/outage states. Runtime-only unit discovery retains pure size/hash assertions without Playwright; source CI separately runs the browser regression with hash-pinned optional axe, measured 24px targets and mutation-protected 44px disclosure sizing. Staff comprehension protocol is Not run; full WCAG conformance, chat value and operational approval remain unproved |
| Inspect source monitoring and regulatory change reviews (#213) | [Core contract and acceptance audit](../../src/core/README.md#source-change-monitoring-and-review-213) | [Offline orchestrator job](../../src/orchestrator/README.md#offline-source-change-job-213): isolated unverified candidates, versioned source cadence/likelihood, bounded impact, simulated Juan Manuel Servera review, regression/effective-date gates and atomic rollback. No live adapter/timer, candidate publication, actual human legal approval, new endpoint or communication delivery |
| Inspect regulatory security, privacy and audit (#217) | [API acceptance audit](../../src/api/README.md#regulatory-security-privacy-and-audit-217) | [Draft DPIA for DPO review](./research/chat-memory-dpia.md#regulatory-assistant-dpia-draft-for-dpo-review-2026-10-16-refs-217): separate chat capability, unknown/simulated retention, atomic SQL turn/referral/audit, bounded content-free usage and explicit human reasons. 2026-10-27 engineering delta does not complete DPO periods/rights, live Entra/SQL or legal acceptance |
| Inspect bounded document rescans and retention authority (#117) | [Offline job contract](../../src/orchestrator/README.md#bounded-document-rescan-job-117) | [Synthetic engineering boundary](./research/retrofit-synthetic-data/README.md#pending-document-rescan-engineering-boundary-2026-10-17-refs-117): original Review Not accepted retained byte-exact; correction ONE fixes recovery/scanner boundaries and coordinator reports independent closure. Final correction TWO restores driverless SQLite/help with failing-first real discovery, native SQL error sanitization and authorized merged396 integration parity. Final coordinator clearance pending; no second full Review/self-Pass. Real Defender, hosted cadence and owner/Legal/DPO approvals remain unmet |
| Design Awaab's Law, damp and mould or safety controls | [social-housing-regulation/](./regulatory/social-housing-regulation/) | [Company Profile Research](./research/company/company-profile-research.md) |
| Design sensor data capture, map signals or prioritisation | [Sensor Data Capture, Analysis and Map](../adrs/0002-pilot-readiness-architecture.md#sensor-data-capture-analysis-and-map) | [Case Study 48 Addendum](../case_study_48_addendum.md#sensor-data-capture-analysis-and-map-demonstrator-design) and BRD RULE-014/AC-047; simulator only, with sensor inventory and operational thresholds still open |
| Reproduce synthetic generator outputs and plan a refresh (Refs #176) | [Offline acceptance audit](./research/retrofit-synthetic-data/README.md#offline-acceptance-audit-2026-10-16-refs-176) | [Fabric CLI replay inputs](../../src/core/README.md#datasets-fixtures-and-synthetic-tools) and proposed refresh policy: exact consumed-input/date provenance, byte-level generator/sensor evidence and nonempty-snapshot refusal. Original OSM-backed register generator and pinned inputs remain absent; historical manifests and live records are unchanged, owner policy adoption is not inferred; candidate (unmerged) document generators record `generator_revision` for new output only, [document fixtures note](./research/retrofit-synthetic-data/README.md#document-and-form-fixtures-2026-10-15) |
| Select historical outdoor climate evidence (Refs #178) | [Online climate comparison, source register and criterion audit](./research/iot-sensor-analytics-research-plan.md#historical-climate-evidence-2026-10-17-refs-178) | Official coverage/resolution/terms comparison; exact regional HadUK-Grid v1.3.2.ceda context candidate/OGL citation, CEDA login blocker and [retrieved Durham monthly temperature statistics](./research/climate-source-evidence-178.json). 351 accepted 1991-2020 pairs, no RH or replay-envelope claim; synthetic generator unchanged. Owner licence/reuse approval UNMET; issue remains open |
| Paired climate access check (Refs #178) | [Access blocker section](./research/iot-sensor-analytics-research-plan.md#paired-historical-climate-access-check-2026-10-21-refs-178) | Anonymous MIDAS files need CEDA login; EA Hydrology has no humidity; [blocker record](./research/climate-paired-source-blocker-178.json). No bounds, owner approval UNMET |
| Modelled paired climate source (Refs #178) | [Alternative source section](./research/iot-sensor-analytics-research-plan.md#alternative-modelled-paired-climate-source-2026-10-22-refs-178) | Open-Meteo ERA5 hourly Durham 2023 sample, [bounds report](./research/climate-paired-bounds-178.json), labelled modelled; NASA POWER cross-check with retained API identity/version provenance; licence, precision and representativeness pending |
| Design EPC C, energy standard or grant logic | [energy-efficiency/](./regulatory/energy-efficiency/) and [retrofit-standards-and-funding/](./regulatory/retrofit-standards-and-funding/) | [UK Social Housing Baseline Research](./research/sector/uk-social-housing-baseline-research.md) |
| Assess Responsible AI and operational activation | [RAI release position and verified recovery](../case_study_48_addendum.md#responsible-ai-release-position-2026-10-14) | [PRD RAI contract](../prds/zava-forward-retrofit-programme-demonstrator.md#responsible-ai-release-and-oversight-contract-2026-10-14) and [ADR control plane](../adrs/0002-pilot-readiness-architecture.md#responsible-ai-control-plane-2026-10-14); proposals pending human acceptance, not compliance certification |
| Inspect task-bound AI release admission (#219) | [Core release contract](../../src/core/README.md#task-bound-rai-release-records-219) | [API and synthetic HTTP exercise](../../src/api/README.md#rai-task-release-api-219): extended existing SQL records, exact activation binding and material-change invalidation; JSON inference denies without SQL evidence. OQ-017 holders, real evaluation/attestation and live approval remain open |
| Inspect proposed meaningful human-review protocol (#223) | [Agents README protocol](../../src/agents/README.md#meaningful-human-review-protocol-223-proposed-not-run) | Preparation only, Not run: seeded critical-error case classes, baseline and automation-bias controls, retention, OQ-017 authority evidence, denominators and full-effort comparators. All thresholds, samples, roles and approvals are PROPOSED/UNFILLED; #108 and the unapproved #222 manifest remain dependencies; no #223 criterion is met |
| Handle resident data, consent or automated decisions | [data-protection/](./regulatory/data-protection/) | [Agentic Retrofit Programme BRD](../brds/agentic-retrofit-programme-brd.md) |
| Record resident decisions, representative authority or pause/withdrawal (#86) | [Resident API and evidence limits](../../src/api/README.md#resident-decisions-and-representative-api-86) | [Core scoped-decision contract](../../src/core/README.md#resident-decisions-and-representatives-86): supplied human answers, task/date/contact authority, isolated work/QA dependencies and independent review; owner-confirmed five-year first-contact retention restarts from the first recorded contact after manager-approved deletion, using a personal-data-free boundary tombstone, without reviving consent. Field matrix and synthetic SQL verification remain; formal complaint integration, historical erasure design, contact/identity reconciliation and human acceptance remain open |
| Write or review requirements | [Agentic Retrofit Programme BRD](../brds/agentic-retrofit-programme-brd.md) | [Retrofit Flow and Constraint Discovery Brief](../brds/retrofit-flow-discovery-brief.md) |
| Review the optional resident proposal (#441) | [Dated addendum scope](../case_study_48_addendum.md#optional-resident-service-proposal-2026-10-23-441) and [six synthetic scripts](./research/ux/customer-journeys/residents.md#proposed-optional-resident-increment-2026-10-23-441) | Merged unsigned BRD v0.21.0/PRD v0.20.0; resident IDs preserved at BRD FR-053 to FR-062/AC-104 to AC-126 and PRD FR-062 to FR-071/AC-111 to AC-140; staff-access IDs follow at BRD FR-063/064/AC-127 to AC-132 and PRD FR-072/073/AC-141 to AC-147. Pre-merge resident quality result remains FAIL/Validate BLOCKED/Finalize NOT_EVALUATED with seven findings; no exact merged-candidate assessment. Routine policy/managed identity/roles remain proposed and inactive; [UNREGISTERED architecture proposal and assets](research/reports/2026-12-04/tracking-retirement/evidence/changes/2026-10-23/resident-portal-requirements-441/resident-service-unregistered-proposal.md), id null, full registration UNMET, OD-52-55 open |
| Review draft resident PRD/backlog readiness before implementation (#441) | [Draft backlog, slices, trace, sizing unknowns](research/reports/2026-12-04/tracking-retirement/evidence/changes/2026-10-25/resident-prd-backlog-readiness-441-draft-backlog.md) | [PRD target applicability](../prds/zava-forward-retrofit-programme-demonstrator.md#target-applicability-and-precedence-owner-decisions-2026-10-24) and [research](research/reports/2026-12-04/tracking-retirement/evidence/research/2026-10-25/resident-prd-backlog-readiness-441-research.md): owner decisions 2026-10-24, documentation and draft backlog only, owner acceptance pending, no implementation issues, date not yet estimable, seven quality findings and OD-52-55 retained |
| Build or review a subsequent AMA prototype/PoC/MVP | [Subsequent Application Exercise Builds](../case_study_48_addendum.md#subsequent-application-exercise-builds-2026-10-11) | BRD CON-007/AC-086 and PRD CON-009/AC-057 require actual AI/SQL/Azure on continuing generated data; [current model learning](../ideas/typesafe-system-one-agent-fit.md#observed-feasibility-and-parallel-value-experiment-2026-10-11) separates feasibility from parallel-experiment benefit |
| Plan or approve finite paid Azure demo, evaluation or validation spend | [Current scoped cost refresh and minimum demo](../case_study_48_addendum.md#current-scoped-cost-refresh-and-minimum-demo-proposal-2026-10-23) | 2026-10-23 read-only RG `ama` actual USD 261.82; conditional RG service-derived month-end USD 457.34, not a measured complete-post-change-day run rate or all-in forecast. Subscription actual/forecast reads failed, so all-in cost/headroom stay Unknown despite all 91 visible resources being in `ama`. USD 700 replacement all-in October ceiling and 2026-10-25T16:02Z expiry unchanged. Proposed shared two-hour existing-resource demo separates welcome from sign-in/SQL/private Blob/one AI draft; exact incremental prices and separate approval still block activation. [Infrastructure runbook](../../infra/README.md) and original USD 500/535.33 historical evidence retained; no site-usability or issue acceptance claim |
| Retire a draft experiment or decide what to carry forward | [PM/UX draft closure review](./research/gap-analysis-next-build.md#draft-experiment-closure-review-2026-10-13) | Pinned #19/#24/#27 learning-only retirement recommendations, unresolved #58 capability queue, [UX evidence](./research/ux/prototype-learnings-and-simplicity-review.md#draft-ux-closure-review-2026-10-13) and [ADR regressions](../adrs/0002-pilot-readiness-architecture.md#retained-draft-architecture-learning-2026-10-13); owner-authorized PR closure is not product acceptance or resource teardown |
| Refine prototype usability from owner feedback | [Owner Usability Feedback (2026-10-07)](./research/ux/zava-forward-prototype-profile-review.md#owner-usability-feedback-2026-10-07) | [Zava Forward Workbench PRD](../prds/zava-forward-retrofit-programme-demonstrator.md); reported impressions and proposed checks are not verified implementation or acceptance |
| Navigate or reset the shared role workbench (#152) | [Shared workbench IA](../../src/api/README.md#shared-workbench-information-architecture-152) | [Dated UX implementation boundary](./research/ux/zava-forward-prototype-profile-review.md#shared-workbench-ia-engineering-slice-2026-10-15); server-described existing rights, own-queue reset, expanded safety and partial manifest. Supported devices and complete eleven-profile/nine-workflow acceptance remain open |
| Find what the 2026-11-20 staff workbench UX review reported, what changed and what is still open | [Staff workbench UX review](./research/ux/staff-workbench-ux-review-2026-11-20.md) | [Case workspace update](./research/ux/employee-case-workspace-redesign.md#staff-workbench-ux-update-2026-11-20), [labelled-field pattern](./research/ux/design-system.md#labelled-field-and-check-row), [accessibility status](./research/ux/wcag-conformance-baseline.md#staff-workbench-ux-update-status-2026-11-20) and [API guide](../../src/api/README.md#staff-case-screen-ux-update-2026-11-20): engineering checks on synthetic data only, 64 findings with dispositions, a second pass of two final reviews (49 and 24 criteria) with their new defects and outcomes, eleven decisions taken on the owner's behalf (including the owner-requested removal of the focus frame on the main container, accessibility review pending) and the open owner decisions; no user, screen-reader or conformance evidence |
| Review the proposed Programme case queue and paging state design (#156, #230) | [Programme queue and paging proposed v1 design](./research/ux/customer-journeys/programme.md#programme-case-queue-and-paging-proposed-v1-state-and-recovery-design-2026-11-10-refs-156-230-149) | Dated 2026-11-10 textual wireframes and state/recovery design for one screen at pin `b471c56a0`; PROPOSED, pending named review, not approved. Partial scope only: not other #230 roles, the other individual traces or whole #156 criterion 1; the [design-trace register](./research/ux/zava-forward-prototype-profile-review.md#known-screen-features-and-exact-trace-or-gap) stays Blocked |
| Inspect role task queues, shared case context and versioned reset (#76) | [Definitions and API contract](../../src/api/README.md#role-task-queues-and-shared-case-context-76) | [Before/after parity audit](../architecture/mvp-to-src-parity-matrix.md#role-task-queue-offline-slice-2026-10-16), [core read model](../../src/core/README.md#derived-role-task-queues-76) and [generated 60k queue timings (#327)](../../src/core/README.md#generated-60000-case-queue-timing-327-2026-10-16); indexed SQL membership maintained with writes/backfill, retained hot IDs and request-time authorisation/projection. Cold post-write medians 1.06-1.24 s versus 2.85-3.49 s; global ranking and full shared/clock/policy refresh costs remain. Draft priority policy, owner queue/role/redaction ratification, human and live-platform acceptance remain open |
| Understand all users' motivations, pains, gains and agent-assisted journeys | [Customer Journey Atlas](./research/ux/customer-journeys/customer-journey-atlas.md) | Nine linked company-role contributions, 28 stage-based maps, nomination/source-change subjourneys and 24 bounded opportunities; research hypotheses with current-delivery reconciliation, not observed user validation or approved features |
| Run the five journey learning-test bundles against non-AI comparators (#129) | [Journey learning-test bundles protocol](./research/ux/journey-learning-test-bundles.md) | Protocol (2026-11-03) plus a deterministic net-effort comparison helper in `src/core` (2026-11-04) tested on constructed inputs only, a bounded constructed-input command, scenario tests and a protocol-to-scorer drift test (2026-11-17): comparators, six-component net-effort measure, stop rules, O10/O18-O20 exclusion; no experiment run; atlas-owner mapping confirmation, including O16 overlap, unmet |
| Trace atlas themes and the eleven role journeys to screens (#233) | [Atlas findings and role journeys traced to screens](./research/ux/atlas-screen-trace.md) | Hypotheses until #155; all twelve screens are registered on main (2026-11-02 refresh); checker `src/core` `zava_forward.core.atlas_screen_trace`; static source guardrail test added 2026-11-02; bounded Chromium check of the tension sequence on one synthetic home added 2026-11-05 (`src/api/checks/atlas_tensions_browser_check.py`, engineering evidence only; extended 2026-11-10 to the technical and quality per-home screens; connected walkthrough not shown); rendered accessibility, design-system acceptance and user validation unproven |
| Find the journey, task flow, design artefact and gap for each role screen, chat panel and alert surface (#156) | [Screen to journey, task flow and design artefact traceability](./research/ux/screen-design-traceability.md) | Link and gap register only; twelve screens have no wireframe, no human design acceptance, criterion 1 of #156 stays unmet |
| Verify the five-element profile journey contract and connected same-home walkthrough invariants (#134) | [Profile journey contract and connected same-home journey acceptance](./research/ux/profile-journey-contract.md) | Code-testable contract across eleven perspectives plus shared facts, PR-002 contractor/non-reason redaction, handover preconditions and plain-language `Current owner` / `Next action` continuity across the six staff profiles, contractor view and read-only resident portal (`src/core` `profile_journey_contract`, `role-screens.js`, `test_profile_journey_contract.py`, `test_same_home_profile_journey_acceptance.py`); synthetic engineering evidence only (`accepted = False`), live walkthroughs (#155), AT conformance (#151) and `AC-034` to `AC-043` human/resident sign-off remain `not-established` |
| Plan, validate or evaluate the moderated usability testing programme and labelled synthetic walkthrough baseline (#155) | [Usability testing programme plan](./research/ux/usability-test-programme-plan.md) | Complete moderated test specification and deterministic `src/core` `zava_forward.core.usability_programme` validator/evaluator: 21 contract-derived scripts (`T0`, `T1` to `T8`, `R-J1` to `R-R1`, `B1` to `B5`), 5 to 8 participants per role across 13 cohorts plus 2 to 3 `proxy-pilot`, accessibility and separate consent rules, `SA-010` prior `named_human` staff agreement and sub-5 `None` cell masking, mandatory GitHub backlog links on findings, and `Synthetic walkthrough - not user validation` (`not_user_validation = True`) baseline retaining negative and inconclusive outcomes; all human participant sessions, staff `SA-010` agreement and DPO decisions remain `Not run` |
| Compare Azure development with M365 and business-platform implementation | [Implementation Options and Provisional Platform Recommendation](../case_study_48_addendum.md#implementation-options-and-provisional-platform-recommendation) | [Agentic Retrofit Programme BRD](../brds/agentic-retrofit-programme-brd.md) and [Capstone Assessment Guide](./method/ama-capstone-assessment-guide.md) |
| Evaluate a new idea | [Idea Register](../ideas/idea-register.md) | [Case Study 48 Addendum](../case_study_48_addendum.md) |
| Migrate company/programme branding to Zava North Homes / Zava Forward | [One-off migration script and guide](../../tools/rename-zava.md) | Dry-run inventory, tracked text/paths, PPTX/YAML/logo handling, readable image assets and historical exceptions; [observed from-empty Azure rebuild](../../infra/README.md#from-empty-rebuild-observed-on-2026-10-12), real SQL/model checks, [callback-only initialization](../../infra/README.md#post-deployment-api-authentication-initialization) and [tenant provisioning consent boundary](../../infra/README.md#api-registration-management-with-the-existing-m365-session) |
| Configure public workbench entry and own Entra account photos | [Public welcome and Microsoft account photos](../../infra/README.md#public-welcome-and-microsoft-account-photos) | Exact public exemptions, delegated own-user User.Read, private token store/daily renewal, image-only Blob CSP and binary-render regression; real-user acceptance remains separate |
| Initialize tenant people and workbench roles | [Tenant staff and application-role initialization](../../infra/README.md#tenant-staff-and-application-role-initialization) | Demo-only seeded missing/template roster generation from existing SQL codes/roles/scoped Contractor and verified eligible Graph members; persisted private mappings, app-role plus SQL oid binding, preserved history and required cached-roster restart. Exercise allocation is not competence or delegated authority |
| Diagnose Microsoft account switching or interpret deployment learning | [Account selection and safe flow diagnostics](../../infra/README.md#account-selection-and-safe-flow-diagnostics) | [ADR identity/session mechanics](../adrs/0002-pilot-readiness-architecture.md#observed-exercise-identity-and-session-learning-2026-10-13), [PRD learning](../prds/zava-forward-retrofit-programme-demonstrator.md#review-learning-disposition) and [dated addendum observations](../case_study_48_addendum.md#observed-deployment-and-identity-learning-2026-10-1213); chooser routes/logs are not authenticated-session acceptance |
| Understand or provision staff sign-in and the application administrator (Refs #360) | [ADR 0002 Entra-authoritative decision](../adrs/0002-pilot-readiness-architecture.md#entra-authoritative-staff-access-owner-decision-2026-10-24-refs-360) | [BRD CON-008/FR-063/FR-064](../brds/agentic-retrofit-programme-brd.md), [PRD DD-010/FR-072/FR-073/AC-141 to AC-147](../prds/zava-forward-retrofit-programme-demonstrator.md) and the [provisioning steps](../../infra/README.md#tenant-staff-and-application-role-initialization); owner-directed design, not evidence of deployment or a real-user session, and the SQL staff-binding route is historical |
| Understand the staff-mediated contractor intake decision record (Refs #132) | [ADR 0007 owner direction reported for the synthetic demonstrator](../adrs/0007-contractor-intake-staff-mediated-proposal.md#owner-direction-reported-for-the-synthetic-demonstrator-2026-11-09-refs-132) | [ADR 0002 staff identity decision](../adrs/0002-pilot-readiness-architecture.md#entra-authoritative-staff-access-owner-decision-2026-10-24-refs-360); owner direction reported on the issue for the synthetic demonstrator only (relayed source), ADR 0007 stays Proposed, no formal acceptance of option A, provider portal, #116 and production identity unresolved, escalation owner unknown, no criterion ticked |
| Review Azure Policy, Defender plans, locks, tags or policy exceptions | [Governance controls](../../infra/README.md#governance-controls) | Audit-mode policy, Free-until-approved Defender plans, pilot locks, tag standard and EX-001; cost, expiry and Deny stance open |
| Configure dev, test and pilot environment parameters (Refs #137) | [Environment strategy](../../infra/README.md#environments) | One differences table, independent development opt-outs, always-private SQL, recorded region/quota reference gates, naming/tagging and ama-only deployment wrapper. Pilot region/subscription ownership and fresh capability/quota checks remain open; offline evidence is not deployment acceptance |
| Release source images and deploy through GitHub (Refs #138) | [Deployment pipeline](../../infra/README.md#github-deployment-pipeline-refs-138) | Trusted PR what-if, protected per-environment OIDC release, four scanned run-versioned images and immutable digest apply, strict health/authentication denials and SQL-private checks. [Infra test setup](../../infra/README.md#quality-gates) pins test-only PyYAML in both CI consumers with dependency-removal regressions. Offline tests only; federation, actual approvals, private runners, quarantine release and all live criteria remain unverified |
| Inspect offline infrastructure quality gates (#139) | [Infra quality gates](../../infra/README.md#quality-gates) | Error-level lint, per-service compiled controls, profile/guard matrix and mutation regressions in existing CI jobs; positive audit-retention bound and corrected built-in policy IDs. Unlocked policies, live ARM/network acceptance and #138 remain separate |
| Audit hardened source deployment and scans (#118) | [Criterion audit](../architecture/cutover-evidence-pack.md#deployment-hardening-audit-118-2026-10-16) | [Image contracts](../../src/README.md#hardened-image-ci-118) and [hosting limitation](../../infra/README.md#hardened-source-image-rollout-118): non-root images without a startup guard; local/CI Docker kernel controls, fixable-only vulnerability gate and uploaded full/unfixed-inclusive reports. Hosted enforcement remains Partial; edge stays gated/off and disabled Defender opt-in preserves existing plans |
| Preserve job images on infrastructure redeploy (#322) | [Orchestrator image selection](../../infra/README.md#orchestrator-image-selection-322) | Empty Bicep image means placeholder; deploy wrapper retains an existing real job image, otherwise newest registry tag, otherwise warned placeholder. Conflicts and lookup failures stop deployment. Fake-az and compiled-template mutation tests are offline evidence, not Azure rollout; #138 integration remains separate |
| Review identities, role assignments or Entra registration | [Identity and role assignments](../../infra/README.md#identity-and-role-assignments-issue-141) | Matrix checked against Bicep, no-shared-key tests, declarative app roles; owner sign-off, B2B guests and live comparison open |
| Set up or repair API/Front Door Entra sign-in (Refs #351, Refs #344) | [One-command Entra setup](../../infra/README.md#post-deployment-api-authentication-initialization) | [API registration management](../../infra/README.md#api-registration-management-with-the-existing-m365-session): isolated device login, tag/origin discovery, additive roles/roster, pre-write planned-conflict rejection, metadata-only vault preflight, no-op provisioning checks and preserved Custom edge headers; 177 offline tests and three killed safeguard mutations, not live tenant/SQL/browser acceptance |
| Rotate Key Vault secrets or review vault access | [Key Vault secret lifecycle](../../infra/README.md#key-vault-secret-lifecycle) | Inventory, expiry alerts, rotation order and access review; live rotation and owners open |
| Hand over the current #65 deployment or assess what merging approves | [Current exercise handover](../../infra/README.md#current-exercise-handover-2026-10-13) | [ADR delivery delta](../adrs/0002-pilot-readiness-architecture.md#current-exercise-delivery-delta-2026-10-13), [MVP limits](../../src/api/README.md#honest-limits) and [migration history exceptions](../../tools/rename-zava.md#deliberate-exceptions-and-edge-cases); historical identifiers stay exact and document merge does not approve product/pilot/production gates |
| Design System One scoring or assisted funding forms | [Decision 1 reassessment](../ideas/typesafe-system-one-agent-fit.md#microsoft-decision-1-reassessment-2026-10-10) | [PRD AI/form contract](../prds/zava-forward-retrofit-programme-demonstrator.md#ai-assisted-decision-coverage); evidenced scheme route, deterministic rules and Finance/human approval remain mandatory |
| Challenge whether a requested agent is needed, or decide what to build instead | [Agent Request Challenge](./research/company/agent-request-challenge.md) | [Agentic Retrofit Programme BRD](../brds/agentic-retrofit-programme-brd.md) |
| Test whether richer inputs (phone photos, geotagging, structured invoices) change any agent verdict | [Agent What-If Study](./research/company/agent-what-if-study.md) | [Agent Request Challenge](./research/company/agent-request-challenge.md) |
| Design pilot measurement, baselines, comparison cohorts or a benefits dashboard | [Pilot Measurement Challenge](./research/company/pilot-measurement-challenge.md) | [Retrofit Flow and Constraint Discovery Brief](../brds/retrofit-flow-discovery-brief.md) |
| Practise constraint discovery, or test workflow and agent concepts on realistic records | [Retrofit Operating-Data Exercise Pack](./research/retrofit-synthetic-data/README.md) and its [data dictionary](./research/retrofit-synthetic-data/data-dictionary.md) | [Retrofit Flow and Constraint Discovery Brief](../brds/retrofit-flow-discovery-brief.md); do not open the owner's answer key until blind findings are recorded |
| Inspect staff-grounding evaluation provenance | [Provenance register](./research/retrofit-synthetic-data/provenance-register.json) and [evaluation guide](../../src/agents/evals/staff-grounding-guide.md) | Native JSON/CSV, v3 rubric, controls, original 1/6 pilot, 3/6 saved/fresh comparisons and 2/6 typed comparison/reassessment are registered. Fresh inference and zero-call republication are separate; labels and scans do not establish broad quality, renewed held-out approval or legal applicability |
| Explain agents in the retrofit process or their proactive use | [Preserved process-map explanation and value tests](./research/company/agent-request-challenge.md#agents-in-the-retrofit-process-2026-10-13) | [Five PRD contracts](../prds/zava-forward-retrofit-programme-demonstrator.md#five-reactive-and-proactive-assistants-2026-10-13), [runtime/config/API](../../src/agents/README.md#five-retrofit-assistants-2026-10-13-implementation) and [ledger/source evidence](../adrs/0002-pilot-readiness-architecture.md#fresh-ledger-and-synthetic-coverage-learning-2026-10-13). Image05/enriched ledger baseline serves in revision12; five real operator model paths and SQL content survive restart, with no human/browser/semantic/value acceptance claim. Normal assistant authority remains off after bounded QA |
| Populate or rebuild the synthetic MVP operating baseline | [Dated generator recipe and coverage](./research/retrofit-synthetic-data/README.md#mvp-operational-coverage-2026-10-13); [needs inventory and phase gate](./research/retrofit-synthetic-data/README.md#synthetic-data-needs-inventory-and-phase-gate-2026-10-15); [versioned scenario/inventory review](./research/retrofit-synthetic-data/scenario-manifest.json); seeds, manifests and [refresh policy](./research/retrofit-synthetic-data/README.md#determinism-manifests-and-refresh-policy-2026-10-15) | [Provenance register](./research/retrofit-synthetic-data/provenance-register.json) and [dataset coverage](./research/retrofit-synthetic-data/data-dictionary.md#dataset-coverage-and-provenance), [Private JSON schema](./research/retrofit-synthetic-data/data-dictionary.md#separate-private-mvp-json-extension), 60000 stock versus 980 cases; [src scale/sensor recipes](../../src/core/README.md#datasets-fixtures-and-synthetic-tools) record date/revision and refuse nonempty refresh targets. The [coverage baseline CLI](../../src/core/README.md#generator-coverage-baseline-167) checks all 13 route shapes and covered/delivered consistency; issue existence is not assessed. The opt-in `--register` check reports per-row `is_synthetic=true` conformance for a supplied CSV register, as SN-01 evidence only. Missing/deferred needs are open gaps with exit 1; partial child routes retain exit 0, not generated-output conformity or owner approval. The scale fixture (v1.3.0) now labels every record `is_synthetic=true`; other generated outputs are not assessed by this change. Private stock generator and policy approval, full #103 profile/workflow evidence and owner ratification remain open; retain private tenant staff bindings and require effective reset authority before changing Azure SQL |
| Resolve stock references and generate fabric assumptions (#168) | [Stock-to-case synthesis](./research/retrofit-synthetic-data/README.md#stock-to-case-link-and-fabric-attributes-2026-10-15) and [core CLI/schema](../../src/core/README.md#stock-fabric-and-case-references-168) | SN-01 stays partial: installed core reuses v1 seeded draws, diagnoses missing/ambiguous references, labels shared anchors as non-unit evidence and writes fresh private ZF_DATA snapshots. Connected fictional 60000/980 and SQLite evidence does not validate private stock reproduction, owner field/unit reconciliation or AI/SQL Server/Azure/human acceptance |
| Generate historical synthetic sensor series (#177) | [Register-backed sensor recipe](../../src/core/README.md#register-backed-sensor-history-177) and [determinism synthesis](./research/retrofit-synthetic-data/README.md#determinism-manifests-and-refresh-policy-2026-10-15) | Explicit sorted register subset, merged v1 fabric, synthetic granted/declined/unknown choices, coverage and portable stock-mode DDL; legacy fixture bytes retained. [Opt-in #182 fault packets](../../src/core/README.md#opt-in-sensor-fault-packets-182) add seeded configurable classes and separate evaluator truth, with no embedded analysis labels. Packet-rate exercise semantics, 15 detected mutants and tiny synthetic replay are not scientific/live acceptance; climate/licence, dated measures, behaviour, #183/#110 integration and real-platform/human evidence remain open |
| Prepare or challenge the final presentation, architecture or pitch | [Capstone Assessment Guide](./method/ama-capstone-assessment-guide.md) | [Project Memory](./memory.md), [Case Study 48 Addendum](../case_study_48_addendum.md), AMA mentor progress review (no delivery copy on `main`; working files under `.copilot-tracking/ppt/2026-09-26/ama-mentor-progress-review/`) and [85-day roadmap](../case-study-85-day-roadmap.svg) |
| Build or rehearse the current capstone presentation and demo | [Working set](../capstone/README.md), [DT journey/method](../capstone/source/diagrams/discovery-journey/text-equivalent.md), [future register](../capstone/source/roadmap-recommendations.md), [pitch](../capstone/pitch/README.md) and [demo](../capstone/demo/runbook.md) | Product-first 55-slide deck (current physical numbering after the page 13 deployment slide): discovery 8, resident journey 14, built Workbench/adoption 15-16, future-only history/ontology proposal 24-25. Editable Excalidraw/SVG/PNG and all media retained; original actions, timing and protected costs preserved. Rehearsal, hosted grade, direct user validation and live acceptance remain separate |
| Explain the solution architecture to executives or technical architects | [Executive and technical Excalidraw views](../architecture/README.md) | Source-linked interactions, official Azure icons, current single-API assistants versus deferred workers, development network exceptions and conditional M365; [ADR 0001](../adrs/0001-azure-architecture.md) and [ADR 0002](../adrs/0002-pilot-readiness-architecture.md) retain decision history |
| Understand the case conversation panel (cited, labelled, proposal-only chat) | [src/api README, Conversation panel](../../src/api/README.md) | Issue #159 slice in `src/` (core `chat_panel`, agents `chat`, web `chat.js`); screen-reader test, live model run and real chat data are not evidenced; issue #164 adds lexical refusal and [offline evaluation](../../src/agents/README.md#ai-evaluation-harness); open critical gaps block success and enablement, scripted unsupported cited claims are withheld by a lexical check (paraphrases can bypass it), and model refusal is unmeasured; thresholds, reviewer and enablement are owner decisions |
| Return, reopen or hand off a case (#83) | [Workflow API and boundaries](../../src/api/README.md#return-and-handoff-api-83) | [Core accountability contract](../../src/core/README.md#return-reopen-and-handoff-accountability-83): authenticated provenance, distinct receipt/acceptance/escalation/completion, sender chase responsibility and resident-update continuity; approved operational timing (BG-010/OD-09), live Azure/model and human acceptance remain unmet |
| Compare stock sources and record human technical decisions (#84) | [Staff API and rendered synthetic check](../../src/api/README.md#stock-reconciliation-api-84) | [Core contract](../../src/core/README.md#stock-comparisons-and-human-technical-sign-offs-84) and [2026-10-17 continuation](./research/ux/zava-forward-prototype-profile-review.md#assessment-reconciliation-engineering-continuation-2026-10-17-84): original Review Not accepted retained; correction ONE disarms failed writes/audits before fallible reload, preserving original error and forcing next-operation reload. Ten actual local SQL Server tests pass including early/persistent faults; bounded independent verification closes RV-001 for the correction. Four mechanisms/current authority retained; source/eligibility authority and human/full-BRD/live acceptance remain open |
| Refer hazards without owning the hazard service (#85) | [Hazard referral API and evidence limits](../../src/api/README.md#hazard-referral-and-retrofit-hold-api-85) | [Core home-hold contract](../../src/core/README.md#hazard-referral-and-home-retrofit-holds-85) and [dated evidence audit](./research/ux/zava-forward-prototype-profile-review.md#hazard-referral-evidence-engineering-continuation-2026-10-17-85): existing separate sent/receipt/acceptance, scope/follow-up and external times retained; current caller/destination, email/code/OID independence and failed-event audit quarantine exercised on fictional JSON/SQLite and actual loopback SQL Server. Original independent Review Not accepted; correction ONE separates acknowledged commit from failed synchronization, with exactly-once audit and explicit committed-outcome evidence. Independent final-head closure pending. JSON uncertainty explicit; no UI change. Operational policy, verified transport and Azure/model/human acceptance remain open |
| Inspect building shared systems, dependencies, stopped works and costs | [Core building model](../../src/core/README.md#building-shared-context-issue-75) | [Staff API/view](../../src/api/README.md#building-shared-context-issue-75); #75 adds explicit home/package scopes, read-only source assertions and Finance-only amounts. Home consent, approvals, evidence and allocations stay independent; real register, governed updates and live platform/human acceptance remain open |
| Inspect the synthetic resident feedback preview (#444) | [Resident preview API and start-up](../../src/api/README.md#synthetic-resident-feedback-preview-444) | [Core boundary and fixture](../../src/core/README.md#resident-owned-preview-boundary-444): server-owned fixture identity, default-deny grants, positive-allowlist view, offers versus confirmed arrangements, loopback only. Invented data, read-only, not enrolment, not an approved resident design; PR 442 is input only. Live Azure/SQL/real-AI acceptance and resident enrolment remain separate later gates |
| Inspect the synthetic resident showcase with fake-email sign-in (#462) | [Showcase server, image and checks](../../src/api/README.md#synthetic-resident-showcase-462) | [Core boundary](../../src/core/README.md#synthetic-resident-showcase-boundary-462), [SQL view and read-only principal](../../infra/README.md#synthetic-resident-showcase-sql-boundary-issue-462), [dated UX redesign specification](./research/ux/resident-demo-redesign-2026-11-04.md) and [phase 1 page redesign](../../src/api/README.md#resident-demo-page-redesign-phase-1-462) and [phase 2 sensors and forecast](../../src/api/README.md#sensors-section-and-24-hour-synthetic-forecast-462-phase-2). Local candidate only: shared demo password by design, invented allowlisted records, live criteria blocked; signed-in live walkthrough 2026-11-04 recorded in the [prototype profile review](./research/ux/zava-forward-prototype-profile-review.md#signed-in-live-walkthrough-of-the-resident-showcase-2026-11-04-462)and the [live redesign deploy and signed-in walkthrough](./research/ux/zava-forward-prototype-profile-review.md#live-redesign-deploy-and-signed-in-walkthrough-2026-11-04-refs-462-refs-521) and the [live sensors seed and re-walk](./research/ux/zava-forward-prototype-profile-review.md#live-sensors-seed-and-signed-in-re-walk-2026-11-04-refs-1072-refs-462) |
| Trace source migration and retirement | [Parity matrix and migration order](../architecture/mvp-to-src-parity-matrix.md) | M1-M6 migrated; [owner cut-over sign-off, archive v0.21.0 and remaining acceptance](../architecture/cutover-evidence-pack.md#owner-authorized-directory-retirement-2026-10-27); current guides under `src/` |
| Configure or troubleshoot rubric scoring authentication | [Capstone Rubric Gate](../../.github/rubric/README.md#owner-setup) | Built-in Actions token, job-scoped permissions and Copilot inference eligibility; compilation and a passing score do not establish product acceptance |
| Compare cheaper rubric-scoring models | [Dated Sonnet/Haiku/Luna pilot](./resources/ai-tokenomics.md#rubric-scorer-model-pilot-2026-10-24) | Original final-response pilot plus two pinned-runtime native MCP invocations: one valid append each but nine grade differences and Haiku rationale overlength; not full hosted equivalence or application-model acceptance |
| Complete exact-head validation after a rubric score append | [Rubric publication lifecycle](../../.github/rubric/README.md#post-push-visibility-and-exact-head-completion) | Bounded visibility wait, exact resulting SHA, failed-push/concurrent-movement denial; final-head receipt and independent/hosted checks without recursive scoring |
| Design a looped agent goal | [Capstone Deliverables and Storage Map](../capstone/README.md) | Where each capstone asset (deck, pitch transcripts, thought leadership artifact, code) must be stored for the rubric gate, and which criteria score 0 until it exists |
| Compare feedback-first agent delivery with AI software factories | [Thought-leadership source review](../capstone/thought-leadership/everything-but-the-software/README.md#related-work-review-of-25-october) | Pavlenko et al. v1: bounded optimisation, evidence-scoped memory, qualified efficiency estimates and distinction from the unchanged post-feature consolidation experiment |
| Trace the paper's judgment and skills evidence | [Judgment and skills source revision](../capstone/thought-leadership/everything-but-the-software/README.md#judgment-and-skills-source-revision-29-october) | Anthropic's induced-preference analyst study and Jiang et al. v1: approval versus independent judgment, procedural skills versus history, source locators, scoped method clarifications and author verification still needed; neither study establishes Zava outcomes |
| Trace the industry-led paper revision and its empirical charts | [Industry-led revision](../capstone/thought-leadership/everything-but-the-software/README.md#industry-led-revision-27-october) | Knight Capital, WyCash and PhotoCraft precede AMA; paired repository inheritance, instruction maintenance and context-file costs are distinguished. Published-data charts, source locators, retained counterevidence and unchanged protocol |
| Trace the critique-revised agentic-delivery paper | [Draft v4 revision and boundaries](../capstone/thought-leadership/everything-but-the-software/README.md#critique-revision-25-october) | Observed usability/completion divergence, candidate-mechanism audits, expanded rivals, verified citation corrections and preserved protocol with explicit identification/precision limits; no results, independent empirical review or publication approval |
| Trace the paper's table-flow and exploratory first-pass revision | [Table flow and developmental revision](../capstone/thought-leadership/everything-but-the-software/README.md#table-flow-and-developmental-revision-25-october) | Unchanged title/subtitle; nearby table placement, operational-failure bridge, unresolved H4/H7 definitions and owner-selected exploratory framing; no private-tag amendment or new empirical evidence |
| Trace the broader motivation for the paper's steering hypothesis | [Repository-context revision](../capstone/thought-leadership/everything-but-the-software/README.md#repository-context-and-hypothesis-revision-25-october) | Pinned Aithena, Squad and PhotoCraft observations, dated tracker counts, menu-versus-behaviour distinction and retained counter-evidence; purposive context, not comparative framework results, measured decay or proof of human necessity |
| [Loop Goal Designer Prompt](./method/loop-goal-designer-prompt.md) | [Project Memory](./memory.md) |
| Find public comparator evidence and its limits | [Public housing and nonprofit customer stories](./resources/microsoft-industry-hub.md) | [Case Study 48 Addendum](../case_study_48_addendum.md) |
| Prepare for questions on AI cost, Tokenomics or cost per outcome | [AI Tokenomics](./resources/ai-tokenomics.md) | [Presenter Q&A brief](../capstone/tokenomics-qa-brief.md), [BRD AI economics](../brds/agentic-retrofit-programme-brd.md#ai-consumption-economics-tokenomics) (NFR-012, FR-052, OD-51), PRD NFR-017 and FR-061, [ADR 0001 cost model](../adrs/0001-azure-architecture.md#operational-targets-and-cost-model) and the [Capstone Assessment Guide](./method/ama-capstone-assessment-guide.md) criteria A5, A6, B7 |

## Catalog

### Project Documents

| Document | Summary | Updated |
| --- | --- | --- |
| [Original Case Study 48](../case_study_48_original.md) | Initial problem specification. Preserved unchanged | 2026-09-10 |
| [Case Study 48 Addendum](../case_study_48_addendum.md) | Preserved baseline and mandatory real-platform builds; dated rebuild/identity/session/CI learning and experiment-retirement boundary. Adds proposed RAI release/oversight gates and a provisional humidity/temperature simulator design, map signal and human condition-review path; no sensor inventory, thresholds or production authority is assumed. #19/#24/#27 may retire as learning; #58 needs explicit capability disposition | 2026-10-14 |
| [Recovered RAI baseline audit](./research/reports/2026-10-14/rai-report-ama-20261014.md) | Six-framework bounded audit of original v0.14.0/source baseline: 29 checks, 7 PASS/11 PARTIAL/11 NOT_ASSESSED; 8 MEDIUM/3 LOW residuals. Inline recovery and report contracts validated; baseline report owner-accepted on 2026-10-15 for remediation planning only; controls proposed/Not run, qualified approval pending, live use BLOCKED | 2026-10-14 |
| [Whole-project RAI review](./research/rai/project-rai-review.md) | Evidence: repository-only review of resident/employee sites, five bounded assistants, chat, briefing, IoT, data and infrastructure; dated six-phase NIST AI RMF plan, threat/impact/control catalog and proposed backlog. Unknown: operational acceptance, legal currentness, representative fairness and human/AT effectiveness; no issue creation or source changes | 2026-10-28 |
| [RAI remediation implementation plan](research/reports/2026-12-04/tracking-retirement/evidence/plans/2026-10-15/rai-remediation-plan.md) | Six phases/thirteen tasks covering eleven residuals and eleven unassessed evidence gates; current PRD v0.16.0 IDs, test ownership and default-deny authority. Independent standard critique Complete/Pass; offline engineering ready, real-service/legal/human/live gates remain | 2026-10-15 |
| [RAI remediation backlog coverage review](research/reports/2026-12-04/tracking-retirement/evidence/github-issues/prds/rai-remediation/artifact-analysis.md) | Post-merge Functional Planner review: all thirteen tasks and 22 open checks map to twelve existing issues; owner review added chat issue 164; all thirteen body updates are now applied and verified, without enabling chat or implementing remediation. No issues were created. [Executed handoff](research/reports/2026-12-04/tracking-retirement/evidence/github-issues/prds/rai-remediation/handoff.md) records completed owner review and verified issue updates; operational evidence gates remain. | 2026-10-15 |
| [Agentic Retrofit Programme BRD](../brds/agentic-retrofit-programme-brd.md) | v0.21.0 merged unsigned draft: resident FR-053 to FR-062/AC-104 to AC-126 and Entra staff access FR-063/064/AC-127 to AC-132; NFR-013/014, CON-008, RULE-027/028 and OD-52-55. Counts: 64 FR, 132 AC, 14 NFR, 8 constraints, 28 rules, 13 goals, 55 OD. Routine policy remains OFF; identity, role ownership and assisted parity are proposed. Conditional workload/benefit scenarios are author judgement, no observed/cash/headcount claim. Original FAIL/Define BLOCKED, Govern NOT_EVALUATED, unsigned status and live gates remain | 2026-10-24 |
| [Zava Forward Retrofit Programme Workbench PRD](../prds/zava-forward-retrofit-programme-demonstrator.md) | v0.21.0 unsigned candidate (2026-10-25 records owner resident target, identity and first-milestone decisions with audience-based applicability preserving NFR-002; draft backlog awaits owner acceptance, no date estimable): resident FR-062 to FR-071/AC-111 to AC-140 retained; Entra staff access DD-010/FR-072/073/AC-141 to AC-147 follows. 73 FR, 130 actual AC, 21 NFR, 9 constraints, 5 goals, 10 DD, 31 OQ. Twenty local stories/R0-R5 and full qualified trace elaborate, not approve. Six journeys/five fictional sessions proposed; all30resident and seven staff-access criteria Not run; routine OFF, staff/no-send/history retained. Pre-merge resident assessment FAIL/Validate BLOCKED/Finalize NOT_EVALUATED, singular1<2 and 7CAUTION34COVERED0RISK remains historical; no exact merged-candidate assessment, signed handoff/company/live approval or registered architecture | 2026-10-24 |
| [Resident architecture UNREGISTERED proposal](research/reports/2026-12-04/tracking-retirement/evidence/changes/2026-10-23/resident-portal-requirements-441/resident-service-unregistered-proposal.md) | One evolving issue-specific working candidate reconciled to completed PRD v0.19.1, id null, no lineage/config/numbered ADR. Selected Option B/alternatives, C1-C9 contracts, stages/stories, current seven quality findings, unchanged Excalidraw/SVG/Chrome PNG/text. Prior working bytes and source-to-integrated hashes retained; not accepted supersession. Supported allocator/bootstrap deferred, full registration UNMET; no Govern/deployment/activation claim | 2026-10-23 |
| [Law chat latency and repeat-ask 400 (issue 2952)](research/reports/2026-12-06/issue-2952-law-chat-latency/README.md) | App Insights profile of 18-46 s law-chat answers and the attribution-immutable 400, the fix, and a per-criterion proven/unproven table | 2026-12-06 |
| [Law chat lock wait and read-first dispatch check (issue 2956)](research/reports/2026-12-07/issue-2956-law-chat-latency/README.md) | Lock-wait span attribute and a lock-free no-hold dispatch check that stops model calls queueing on the write lock; per-criterion table, live under-10 s unproven | 2026-12-07 |
| [ADR 0001 Azure Architecture](../adrs/0001-azure-architecture.md) | Proposed full topology with current #65 handover and historical deployment IDs; proposed RAI release/version/incident boundaries apply to future workers, not evidence of isolated identities in the current MVP. Bicep in [infra](../../infra/README.md) | 2026-10-14 |
| [ADR 0002 Pilot-Readiness Architecture](../adrs/0002-pilot-readiness-architecture.md) | Lean five-assistant runtime, corrected shutdown/manual-access contracts, exact local image and actual disposable-SQL contract/recovery coverage. Adds a proposed RAI control plane and simulator-only sensor path through SQL, deterministic trend signals, map overlay and human review queue; device integration, thresholds and production approval remain open | 2026-10-14 |
| [ADR 0003 Journey-Derived Capabilities Runtime Fit](../adrs/0003-journey-derived-capabilities-runtime-fit.md) | Proposed: carry representative authority, confirmed commitments and open remedies in the existing SQL/API runtime and five bounded assistants; IoT Hub as the in-use monitoring ingestion product with deterministic review-only signals; no new assistant authority. Atlas remains hypothesis evidence | 2026-10-14 |
| [ADR 0004 Per-User Agent Chat and Memory](../adrs/0004-per-user-agent-chat-and-memory.md) | Accepted by the owner 2026-10-15 (OD-44); live personal data gated on OD-45 to OD-49: staff-only case-linked threads on the five existing assistants, then opt-in per-user memory in Azure SQL behind a DPIA gate; compares no chat, shared case memory and preview managed memory; open decisions for the owner, DPO and Legal (BRD OD-44 to OD-49; backlog #157 to #164) | 2026-10-15 |
| [ADR 0005 Regulatory Compliance Assistant](../adrs/0005-regulatory-compliance-assistant.md) | Operational proposal; owner permits synthetic development with labelled fictional roles, simulated approvals and original contract/grant fixtures (2026-10-15). No fabricated law, real sign-off or operational authority; versioned sources, deterministic alerts and cited home chat remain subject to qualified review. BRD FR-051, PRD FR-060. Phase 1 law store and read-only viewer implemented in `mvp/` (#210), seeded from the local snapshots; owners and review still unnamed |
| [ADR 0006 Source Layout and Cut-Over Policy](../adrs/0006-src-layout-and-cutover.md) | Accepted 2026-10-15: standard `src` layout with one isolated `zava_forward` package per ADR 0001 workload plus a shared core, module mapping from `mvp/`, move-not-copy rule, phases, cut-over gate, rubric counting and private `mvp/data/` relocation. M1 and M2 (#199) moved the leaves and the core hub (store layer, ledger, domain modules, registry and assistants, ranking policy) into `src/core` with their tests; M5 moved the API server, auth, time capture, web assets, law store, jobs, image build and the remaining tests into `src/api`, `src/core` and `src/orchestrator`, leaving only `mvp/README.md` for M6, which split it into the per-project READMEs under `src/` and left a pointer in `mvp/`; epic #195. Registry excludes for `src/` added in #198; phase 1 skeleton projects, images and per-project CI in #290, indexed in [src/README.md](../../src/README.md) | 2026-10-15 |
| [Document scanning, retention and legal hold design](../design/document-scan-retention-legal-hold.md) | Design (Refs #117): built versus proposed scan-before-availability, retention listing and approval, case-level legal hold; soft-delete and version purge gap, scheduler and Defender activation open for owners; no live resource, no approval | 2026-11-17 |
| [In-Use Monitoring Analytics Research Plan](./research/iot-sensor-analytics-research-plan.md) | R1-R5 indoor-method leads remain unvalidated. Adds official historical climate comparison/register, conditional regional HadUK-Grid recommendation and quality-filtered Durham monthly temperature evidence; humidity/access and owner reuse gates remain unmet. Includes the dated [Azure configuration observation](./research/iot-sensor-analytics-research-plan.md#current-azure-configuration-observation-2026-11-10-refs-184-440) of the existing hub, app and demo job names (ARM configuration only, no ingestion or acceptance proof) | 2026-11-10 |
| [Executive and technical solution architecture](../architecture/README.md) | Two editable Excalidraw views with official Azure SVG icons and SVG/PNG previews, grounded in #68. Executive view explains accountable workflow/value; technical view maps service, identity, storage, model, network, token, operational and deferred interactions. Sensor proposal is documented separately and not depicted as deployed. Static source snapshot, not new deployment or production acceptance | 2026-10-14 |
| [MVP and prototype to src parity matrix](../architecture/mvp-to-src-parity-matrix.md) | Proposal for #197 on the accepted ADR 0006 mapping: per-file outcome for all 128 tracked `mvp/` and `prototype/` files plus 450 retired sandbox files, proposed ADR amendments A1 to A5, review of PRs 235 to 287 (reopen #151 and #175, rebuild assistant dispatch under #107), baseline of 719 tests (92 skipped) and migration order for #199. `prototype/` removed in #202 step 1 (archive tag `v0.21.0`) | 2026-10-15 |
| [MVP and prototype to src parity matrix](../architecture/mvp-to-src-parity-matrix.md) | Proposal for #197 on the accepted ADR 0006 mapping: per-file outcome for all 128 `mvp/` and `prototype/` files tracked before archive tag v0.21.0 plus 450 retired sandbox files, proposed ADR amendments A1 to A5, review of PRs 235 to 287 (reopen #151 and #175, rebuild assistant dispatch under #107), baseline of 719 tests (92 skipped) and migration order for #199. `prototype/` removed in #202 step 1 | 2026-10-15 |
| [Capstone Rubric Review of the Agentic Retrofit Programme BRD](./research/company/capstone-brd-rubric-review.md) | Criterion-by-criterion readiness assessment of the BRD against the FY27 AMA capstone rubric, with floor analysis and a four-gate remediation plan | 2026-09-30 |
| [Retrofit Flow and Constraint Discovery Brief](../brds/retrofit-flow-discovery-brief.md) | Evidence, team and bounded assistant requirements for finding delivery constraints | 2026-09-19 |
| [Idea Register](../ideas/idea-register.md) | Research ideas that are not yet validated requirements | 2026-09-24 |
| [System One Decision Models for Retrofit Agents](../ideas/typesafe-system-one-agent-fit.md) | Dated #58 selection/generation feasibility and parallel experiment boundaries retained; historical revision ca-properwarm-mvp--0000018 restored exactly, not renamed into a fictitious deployment. No calibrated benefit, production selection or blanket spending authority | 2026-10-13 |
| AMA mentor progress review (`docs/presentations/` copy not on `main`) | Published 15-slide deck, including the knowledge-organisation appendix, with Zava branding. Covers research, value challenge, governance, learning and mentor questions. #65 migration validation is recorded; 2026-10-13 audit confirms delivery bytes equal the working PPTX, superseding the earlier publish-blocked note. Existing narrative/layouts were not freshly redesigned. Maintained with `ama-mentor-deck`; working files remain under `.copilot-tracking/ppt/2026-09-26/ama-mentor-progress-review/` | Publication equality checked, 2026-10-13 |
| [Dated evidence review for the paper and Cowork v2 story](./regulatory/reviewed-updates/2026-10-29-presentation-paper-claim-review.md) | Claim table maps all regulatory, funding and sector rows in the source report; preserves source dates and report-level retrieval limits, flags known discrepancies, and routes legal interpretation to human review. Live official-source rechecks failed, so currentness is `unknown` | 2026-10-29 |
| [Applicability review pack for UK automated-decision rules and the EU AI Act](./regulatory/reviewed-updates/2026-11-01-adm-ai-act-applicability-review.md) | Dated official-source check (legislation.gov.uk retrieved 2026-11-01; EUR-Lex AI Act and Regulation (EU) 2026/1744 read 2026-11-17), pending Legal/DPO decision record, review items and non-inference rules for OQ-019 | 2026-11-17 |
| [Legal briefing on UK automated-decision rules and EU AI Act applicability](./research/rai/legal-briefing-adm-ai-act.md) | Briefing for the Legal contact: main points, 10 recommendations and gaps; adds S.I. 2026/82 reg. 5 read on 2026-11-04; EU text still unverified; no decision made. Capstone slide: [legal-briefing-224.pptx](../presentations/legal-briefing-224.pptx) | 2026-11-04 |
| [Historical native agent process map](./resources/capstone-history-retirement-2026-12-04.json) | The superseded deck and exports remain identified in the prior archive receipt, not the current authoring route. The [text equivalent and value tests](./research/company/agent-request-challenge.md#agents-in-the-retrofit-process-2026-10-13) remain available in the agent synthesis | 2026-12-04 |
| [Current Cowork v2 capstone working set](../capstone/README.md) | Pitch in speaking order (21:30 of content, 18:00 for questions); 68 pages and 120 actions, including who we built for, how the answers are measured (evals) and the evaluation runs; pages 7 and 8 call the EPC C aim an objective, not a forecast; model names follow the deployments. Full Azure planning costs, protected AI allocations and a separate six-minute discovery/UK-sovereignty story; source/live, human acceptance and financial authority remain distinct. Prior reviews preserved | 2026-11-27 |
| [UK data boundary and sovereign migration options](../architecture/environment-region-quota-strategy.md#uk-data-boundary-and-sovereign-migration-options-2026-11-27) | Dated public controls versus connected/disconnected Azure Local service matrix; identity/inference/provider exceptions, GA/preview distinctions, model retirement and staged proof/approval gates. Analysis only, not deployment or contractual UK assurance | 2026-11-27 |
| [Historical Zava Forward executive capstone deck](./resources/capstone-history-retirement-2026-12-04.json) | Superseded by Cowork v2 on 2026-10-23; prior archive accounting and exact history recovery refs remain recorded. No fallback scoring or fresh acceptance claim | 2026-12-04 |
| [85-day roadmap](../case-study-85-day-roadmap.svg) | C-suite solution roadmap diagram, with its [Excalidraw source](../case-study-85-day-roadmap.excalidraw) | Binary file |

### Research Syntheses

| Document | Summary | Updated |
| --- | --- | --- |
| [Delivery Bottleneck Analysis](./research/delivery-bottleneck-analysis-2026-10-31.md) | Measured delivery bottlenecks (merge rate, PR size, CI cancels, rubric bot pushes, review loops, heavy gate lock), ranked fixes with estimated savings, owner decisions D1-D7 (decided 2026-11-01, with D4 focused-gate default and D5 review-cycle policy applied in docs and owner-approved deferrals recorded) and a seven-day demo plan. Sample-limited CI data; no workflow or setting changed | 2026-11-01 |
| [Microsoft Fabric Fit Assessment](./research/microsoft-fabric-fit-assessment.md) | Component-level project review and current official Fabric research with independent contrarian challenge. Retain operational API/core/Azure SQL, defer mandatory dedicated Fabric, and conditionally compare selective analytics with SQL/read models plus Power BI. Distinguishes actual generated history, scenario rate, ledger/history/types, private/keyless options, access paths, capacity/licensing and expired spending authority. No implementation, private-data, live benchmark or approval | 2026-10-29 |
| [Housing Association Primer](./research/sector/housing-association-primer.md) | What a UK housing association is, sector scale and archetypes, tenure types, lease responsibility rules for retrofit, resident needs, board capital patterns, funding model and implications for Zava North Homes | 2026-09-25 |
| [UK Social Housing Baseline Research](./research/sector/uk-social-housing-baseline-research.md) | Provisional sector benchmarks for energy, repairs, safety, grants, finance, delivery and quality | 2026-09-11 |
| [UK Social Housing Baseline Source Register](./research/sector/uk-social-housing-baseline-source-register.md) | Official publications and datasets behind each baseline benchmark | 2026-09-11 |
| [Retrofit, Damp and Mould Statistics Report](./research/sector/uk-social-housing-retrofit-damp-stats-report.md) | England-focused EPC, retrofit cost and funding, damp and mould, repairs, complaints and Decent Homes statistics for a 60,000-home landlord, with sources and caveats. National benchmarks are not company facts; Scottish case counts are separate and AI pricing remains third-party and unconfirmed | 2026-10-23 |
| [Company Profile Research](./research/company/company-profile-research.md) | Confirmed not-for-profit status, comparators, modelled customer profile (estimates, not company facts), common sector problems, role map and company gaps for the role agents | 2026-09-26 |
| [Agent Request Challenge](./research/company/agent-request-challenge.md) | Historical role-instrument alternatives, foundation, value tests and disagreements retained. 8 November qualification distinguishes the case's explicit L2-L4/human rights from the research conclusion about end-to-end mechanism; current scope/authority matrix is linked | 2026-11-08 |
| [Agent What-If Study](./research/company/agent-what-if-study.md) | Historical 20-scenario richer-evidence/capacity thought experiment and original verdicts retained. 8 November qualification explains that bounded L3 drafts/L4 flags were already in the brief, not an unrestricted-autonomy request; no task activated | 2026-11-08 |
| [Pilot Measurement Challenge](./research/company/pilot-measurement-challenge.md) | Role-agent challenge of measuring acceleration with a dashboard, short history and non-pilot comparison, plus the owner's modernisation decision: Comparison 1 and 2, frozen protocol, benefits scorecard, guardrails, vanity metrics and history sources | 2026-09-26 |
| [Phase 0 Retrofit-Flow Discovery Contract and Governance Guard](./research/company/phase0-retrofit-flow-discovery-contract.md) | Deterministic `src/core` Phase 0 discovery contract (`discovery_contract`, `discovery_register`, `discovery_flow`) for Issue #124 and `BG-011`: human discovery-owner nomination and `accepted handover` endpoint gate, 15-state / 15-event PAS 2035 lifecycle dictionary (grounded in BSI overview snapshot; licensed PAS 2035 text not held), non-imputed flow/wait/loop evaluation, ranked constraint register requiring both `supporting_evidence` and `contradicting_evidence`, and fail-closed `owner_validated=False` / `candidate_hypothesis_not_company_finding` guard. Live Zava North Homes nomination, domain validation and 12-month extract remain open human gates | 2026-11-15 |
| [Cohort and Missing-Data Evaluation Review Pack](./research/evaluation/cohort-evaluation-review-pack.md) | DRAFT, unapproved, not executed owner review pack for issue #222 (v0.2.0 correction returned for owner approval): synthetic paired-scenario manifest, proposed held-out custody and independent reviewer protocol (roles unfilled), sample-size, error-rule and uncertainty options, critical-error and review-burden handling, Unknown-support policy proposal, AC traceability and owner checklist; no fairness evidence | 2026-10-20 |
| [Issue 108 closure audit](./research/evaluation/issue-108-closure-audit.md) | Per-criterion audit of the AI evaluation harness issue against main `eb51af5c9`: #1771 is on the #1641 parent branch, not main; seven tasks not evaluated; subgroup accounting not on main; offline evidence only, no tick | 2026-11-17 |
| [Tokenomics pitch criteria status (#435)](./research/tokenomics-pitch-criteria-435-live-2026-11-18.md) | Per-criterion proven or unproven record for the three unticked criteria: placement decision proven but deck revalidation not evidenced, mentor confirmation unprovable, finite batch decision proven for the synthetic demo via #432 |
| [Cost per home versus value evidence (#435)](./research/capstone-pitch-435-live-2026-11-26.md) | Cited cost-per-home against funding and time-saved table for the mentor Tokenomics answer; measured batch, planning scenario and Unknown gaps, with per-criterion status |
| [Terra token usage (2026-12-06)](./research/terra-token-usage-2026-12-06.md) | Read-only Azure Monitor split of prompt and generated tokens and requests for eval-terra, eval-luna and standard over 2 days; about 2,048 tokens per Terra request; not a settled cost |
| [Management Overview AI economics (#100)](./research/management-tokenomics-overview-100-live-2026-11-19.md) | Overview card for AI consumption economics added; per-criterion record: tokenomics view proven locally, #440 stabilization unproven |
| [Issue 100 live demo check (#100)](./research/issue-100-live-2026-11-19.md) | Live probe of the deployed demo: /api/progress lacks the AI economics field (image predates the card); criterion 2 proven locally only, #440 criterion unproven | 2026-11-19 |
| [Issue 126 criteria review (#126)](./research/issue-126-live-2026-11-19.md) | Per-criterion proven/unproven table for the demo; tracking of 22 RAI findings is built and tested, the rest needs humans or production | 2026-11-19 |
| [Issue 1259 archive path regressions (#1259)](./research/issue-1259-live-2026-11-19.md) | Regular-file and dangling-link regressions fail with the old guard (6 failures) and pass on current source; hosted checks and independent assessment unproven | 2026-11-19 |
| [Issue 1259 archive path regressions, run 6 (#1259)](./research/2026-11-22-ranking-archive-unusable-1259-live-r6.md) | Seven failures before the fix and 110 passing tests on main 10cad2e413; mocked stat failure noted; hosted checks and independent assessment unproven | 2026-11-22 |
| [Issue 1259 archive path regressions, run 7 (#1259)](./research/2026-11-23-ranking-archive-unusable-1259-live-r7.md) | Seven failures before the fix and 110 passing tests on main 342fad401d; live revisions 0000054 and 0000026 do not host the ranking runner; FULL receipt, hosted checks and independent assessment unproven |
| [Issue 1259 archive path regressions, run 8 (#1259)](./research/2026-11-23-ranking-archive-unusable-1259-live-r8.md) | Real mode-0 parent regression fails before the fix and 111 tests pass; FULL receipt, hosted checks and independent assessment unproven |
| [Issue 1259 real-filesystem regressions, run 10 (#1259)](./research/2026-11-23-ranking-archive-unusable-1259-live-r10.md) | ENOTDIR, ELOOP and EACCES archive paths added to the runner tests; mutation red; FULL receipt, hosted checks and independent assessment unproven |
| [Issue 1259 unlistable archive directory, run 12 (#1259)](./research/2026-12-01-ranking-archive-unusable-1259-live-r12.md) | Mode-0 archive directory scenario added to the runner tests; mutation red; criterion 5 unproven |
| [Coordinator contract criteria (#1204)](./research/coordinator-contract-criteria-1204-live-2026-11-18.md) | Per-sub-claim proven or unproven record for the unticked liveness criterion: instruction text and guard tests proven on main, runtime liveness over all ticks unproven for the demo |
| [Coordinator tick liveness, real window (#1204)](./research/coordinator-tick-log-real-window-1204-live-2026-11-19.md) | `tools/check-tick-log.py` on 216 real coordinator ticks: 0 violations; closure-batch and approval sub-claims unproven because the schema lacks those fields |
| [Issue 1204 criteria re-verification (2026-11-23)](./research/issue-1204-live-2026-11-23.md) | Main 461ac3e804 and live revisions 0000054 and 0000026 checked; 11 checker tests pass; criterion 2 stays unproven until a real window uses the new tick fields |
| [Issue 1204 tick-log closure-progress rule (2026-11-23)](./research/issue-1204-live-r2-2026-11-23.md) | Checker now flags missing closure-review progress and reads extended tick_log columns; 13 tests pass; criterion 2 runtime proof stays owner-gated |
| [Issue 1204 tick-criterion re-check (2026-11-22)](./research/issue-1204-tick-criterion-live-2026-11-22.md) | Checker re-run on all three local tick_logs and 11 passing tests; closure-batch and approval sub-claims still synthetic-only, criterion unticked |
| [Issue 1204 tick-criterion second re-check (2026-11-22)](./research/issue-1204-tick-criterion-live-r2-2026-11-22.md) | Second rescan finds no tick_log with the new fields; checkers and 22 tests pass; criterion 2 stays unticked |
| [Issue 1204 real tick window](./research/issue-1204-real-tick-window-2026-11-19.md) | Checker run on the real 216-tick coordinator log: 0 violations on action, no-progress and recovery rules; closure, approval and global-stop rules unproven |
| [Issue 1204 extended-window re-check (2026-11-27)](./research/issue-1204-extended-window-recheck-2026-11-27.md) | Re-scan finds no extended tick_log window, fixes flaky wall-clock guard tests, criterion 2 stays unproven |
| [Learning-test bundles live audit, second pass (#129)](./research/issue-129-live-r2-2026-11-18.md) | Core and api bundle suites rerun with raw output, signed-in probe of the demo for a bundle route (none discoverable, 403 control), per-criterion table; Atlas-owner mapping unproven |
| [Learning-test bundles live audit, third pass (#129)](./research/issue-129-live-r3-2026-11-18.md) | Suites rerun (26 and 6), CLI refusal check, signed-in probe of revision 0000032; Atlas-owner mapping unproven |
| [Learning-test bundles criterion status, fourth pass (#129)](./research/issue-129-live-r4-2026-11-19.md) | Re-check to 2026-11-19; no unmet code criterion; Atlas-owner mapping unproven |
| [Stabilization checkpoint triage, epic gating and verdicts (#440)](./research/stabilization-checkpoint-triage-440-live-2026-11-18.md) | Four deduplicated issue drafts with severity, reproduction, links and acceptance criteria, the epics each blocking finding gates, and a continue, fix or pivot verdict for the 16 open epics; live re-observation of the time status 500 and anonymous 302 |
| [Checkpoint triage refresh at head 1dddac2e0 (#440)](./research/issue-440-live-checkpoint-refresh-2026-11-19.md) | Which of the four triage drafts still hold at current main (guard violations 11 to 1, golden path largely delivered), and why criteria 7 and 8 stay unproven for the demo |
| [Post-demo deferral wording for #440 criteria 7 and 8](./research/issue-440-post-demo-deferral-wording-2026-11-22.md) | Draft replacement text for the two unticked criteria, deferred until after the demo and awaiting owner approval; the issue itself is not edited |
| [Issue 440 criteria verdict at head 7c5aca476](./research/issue-440-live-criteria-verdict-2026-11-20.md) | Live and local re-observation of the four triage drafts (D1 to D3 delivered) and the verdict for criteria 7 and 8 |
| [Issue 440 criteria verdict at head b6d215334](./research/issue-440-live-criteria-verdict-2026-11-21.md) | Signed-in time capture screenshot on the demo, D1 to D3 re-observed, criterion 7 evidenced for the demo and criterion 8 unproven |
| [Issue 440 criteria verdict at head 0c497160e (third pass)](./research/issue-440-live-criteria-verdict-2026-11-21-r3.md) | Live and local re-observation, static re-read of the coordinator, criterion 7 evidenced for the demo, 8 unproven |
| [Issue 440 criteria verdict at head 6815bc595d](./research/issue-440-live-criteria-verdict-2026-11-23.md) | Live and local re-observation, legacy-reference guard defect fixed, criterion 7 proven except owner approval, 8 unproven |
| [Issue 440 criteria verdict at head 2e968a6583](./research/issue-440-live-criteria-verdict-2026-11-23b.md) | Second 2026-11-23 pass: guard re-observed, duplicate allowlist entry removed, criteria 7 and 8 unchanged |
| [Issue 89 scoped stabilization checkpoint](./research/issue-89-live-stabilization-checkpoint-2026-11-21.md) | Requirement reconciliation, 432 local tests, live read-only capacity probe, per-criterion verdict |
| [Issue 123 criteria verdict at head 0c497160e](./research/issue-123-live-criteria-verdict-2026-11-21.md) | Both open epic criteria unproven with reasons, child states, 175-test governance run and a live unaccepted-handoff 500 finding on the demo data |
| [Issue 123 live re-check and handoff timezone regression tests](./research/issue-123-live-handoff-regression-2026-11-23.md) | Live confirmation that the handoff queue loads, two regression tests for a timezone-less offered time, and both open epic criteria still unproven |
| [Issue 123 D4 golden-file error and per-criterion table](./research/issue-123-live-d4-golden-error-2026-11-19.md) | Re-check of the #440 triage drafts on main, the D4 named configuration error with tests, and what stays unproven |
| [Epic 195 demo proof, per-criterion results](./research/issue-195-live-epic-evidence-2026-11-18.md) | Proven and unproven results for the three unticked epic criteria (checkpoint, child issues, deployed image provenance) and the legacy-reference guard fix for triage draft D2, held back as FULL tier |
| [Epic 208 demo proof, per-criterion results](./research/issue-208-live-epic-evidence-2026-11-19.md) | Per-criterion results for the regulatory assistant epic: local regression passes, children delivered out of ADR phase order, plus a child-order audit test |
| [Epic 208 demo proof, refreshed 2026-11-21](./research/issue-208-live-epic-evidence-2026-11-21.md) | Refreshed per-criterion results for the regulatory assistant epic: #215 and #216 now closed, regression passes, live demo healthy and auth-gated, child order still deviates |
| [Nomination test bootstrap isolation proof (#1847)](./research/nomination-bootstrap-isolation-proof-1847-2026-11-18.md) | Per-criterion proven or unproven record for the six criteria: source, editable and noneditable layouts in both orders, identity and origin probes, the original bootstrap failing (1 failure, 20 errors), and the unrun full gate |
| [Nomination test bootstrap isolation re-run (#1847)](./research/nomination-bootstrap-isolation-rerun-1847-2026-11-22.md) | Third fresh-process pass on main 3219004e90: five criteria proven with retained outputs, the original bootstrap failing again (1 failure, 20 errors), the full gate unrun |
| [Nomination test bootstrap isolation fourth re-run (#1847)](./research/nomination-bootstrap-isolation-rerun-1847-2026-11-23.md) | Fresh-process re-run on head b11b8259bd with live revisions 0000054/0000026 confirmed; criteria 1-5 proven, criterion 6 owner-gated. |
| [Nomination test bootstrap isolation fifth re-run (#1847)](./research/nomination-bootstrap-isolation-rerun-1847-2026-11-23-fifth.md) | Fresh-process re-run on head ac58e5c451 in source, editable and noneditable layouts, both orders; criteria 1-5 proven, criterion 6 owner-gated. |
| [Nomination test bootstrap isolation sixth re-run (#1847)](./research/nomination-bootstrap-isolation-rerun-1847-2026-11-23-sixth.md) | Fresh-process re-run on head 5c08bedd8f in source, editable and noneditable layouts, both orders; criteria 1-5 proven, criterion 6 owner-gated. |
| [Held-out AI batch, tokens per proposal (#432)](./research/ai-heldout-batch-432-live-2026-11-18.md) | Measured live batch on 12 synthetic cases (gpt-4.1-nano): 180 to 225 tokens per proposal, 2,522 total, USD 0.000744 list price under a recorded owner authority; per-criterion status for #432; billing reconciliation not done (owner waiver) | 2026-11-18 |
| [Issue 2061 single external demo environment inventory](./research/issue-2061-live-single-environment-2026-11-19.md) | Read-only live inventory and ADR 0008 (Proposed) for the one-environment demo; criterion 1 built, criteria 2 to 8 unproven | 2026-11-19 |
| [Issue 2061 demo single-environment Bicep profile](./research/issue-2061-demo-single-environment-profile-2026-11-20.md) | Per-criterion proven/unproven status for the implemented profile; what-if 0 Delete; Entra, sign-in and end-to-end unproven | 2026-11-20 |
| [Issue 2061 live single-environment move (sqlTier dtu)](./research/issue-2061-live-single-environment-2026-11-20.md) | Live deploy, old environment deleted, KV 403/200 and employee sign-in proven; telemetry, Entra URIs and gate receipt unproven | 2026-11-20 |
| [Issue 2061 live evidence pass](./research/issue-2061-live-evidence-2026-11-22.md) | Ingress, Entra URI table, employee and resident sign-in, resident identity negative probe, telemetry flow; import flow and stale URI removal unproven | 2026-11-22 |
| [Issue 2061 live evidence pass 2](./research/issue-2061-live-evidence-2026-11-23.md) | Revisions 0000054 and 0000026: import workbook check, map with fresh sensor readings, sign-ins, infra tests; resident identity drift and stale URIs open | 2026-11-23 |
| [Issue 2061 live evidence pass 3](./research/issue-2061-live-evidence-2026-11-27.md) | Read-only live re-check; resident sensor-consent wiring made expressible in Bicep (opt-in, default off); what-if, sign-in re-run and receipt open | 2026-11-27 |
| [Capstone pitch Tokenomics status (#435)](./research/capstone-pitch-435-live-2026-11-18.md) | Per-criterion status for #435 on the synthetic demo: placement decision recorded (earlier note had criterion 1 unevidenced; deck coverage observed, raw output not retained), spend authority proven via #432, mentor confirmation not provable | 2026-11-18 |
| [Capstone pitch Tokenomics status, third pass (#435)](./research/capstone-pitch-435-live-r3-2026-11-18.md) | Per-criterion table with retained deck and Azure read-only outputs: placement decision and spend authority proven, mentor confirmation and timed rehearsal unproven, criterion 3 tick conflicts with the rehearsal notes | 2026-11-18 |
| [Capstone pitch Tokenomics status, fourth pass (#435)](./research/capstone-pitch-435-live-2026-11-20.md) | Retained deck and #432 batch evidence: placement decision and spend authority proven, mentor confirmation unproven; stale batch statement in the rehearsal notes fixed | 2026-11-20 |
| [Capstone pitch Tokenomics status, fifth pass (#435)](./research/capstone-pitch-435-live-2026-11-22.md) | Fresh deck read and demo API check: placement decision and spend authority proven, mentor confirmation unproven; issue text's slide 16 is stale (slide 22) | 2026-11-22 |
| [Capstone pitch Tokenomics status, sixth pass (#435)](./research/capstone-pitch-435-live-2026-11-23.md) | Comparison with main 342fad401d and live revisions 0000054 and 0000026: placement decision and spend authority proven, mentor confirmation unproven; 56 batch adapter tests pass | 2026-11-23 |
| [Capstone pitch Tokenomics status, seventh pass with regression tests (#435)](./research/capstone-pitch-435-live-2026-11-23b.md) | Criteria 1 and 4 proven for the demo, criterion 2 unproven; new deck-placement and batch-authority tests | 2026-11-23 |
| [Capstone pitch model-tier comparison, ninth pass (#435)](./research/capstone-pitch-435-live-2026-11-24.md) | Decision model versus small GPT model versus large LLM for yes/no document checks with dated public sources and evidence labels, slide 22 lead-in placement and computed timing; no saving claimed, mentor and timed rehearsal unproven |
| [Capstone Tokenomics slide B28 and per-criterion status (#435)](./research/capstone-pitch-435-live-2026-11-25.md) | Owner-directed appendix slide B28 added to the capstone deck (56 slides), validation by reload and render, manifest drift and unproven criteria stated | 2026-11-25 |
| [Grounding document popup evidence (#2693)](./research/2026-12-02-issue-2693-grounding-document-popup-evidence.md) | Role-scoped whole-document route, safe Markdown reader, local tests and Playwright proof for R1-R3 and U1-U6; U3 and U5 unproven, live demo not redeployed |
| [Page-level embeddings retrieval (#2829)](./research/2026-12-05-issue-2829-page-embeddings.md) | Page embeddings over the extracted law-store pages with top 4 cosine retrieval, fake-embedder tests, live deployment and 795-page index proof; live SQL indexing and app retrieval unproven |
| [UK and EU deployment options for the demo models (2026-12-06)](./research/uk-model-deployment-options-2026-12-06.md) | Per-region Azure OpenAI deployment types for Terra, Luna, nano and embeddings, with Microsoft's data processing wording; no UK data zone, Terra is GlobalStandard in uksouth; production residency is an open DPO and Legal decision |
| [Foundry staff_reference_grounding eval history](./research/foundry-eval-history-2026-12-06.md) | All 122 Foundry eval runs of 1 to 6 December 2026 in time order, before or after page embeddings, like-for-like nano, Terra and Luna comparison and what is not comparable |
| [Read saved document button evidence (#2740)](./research/2026-12-02-issue-2740-read-button-evidence.md) | Cause (unwired lookup panel, document allowlist 403), fix, local proof and per-criterion table; live demo not redeployed |
| [Withheld safety-rules question evidence (#2736)](./research/2026-12-02-issue-2736-withheld-safety-question-evidence.md) | Root cause (missing safety intent in the rules fallback), fix, local proof; live demo not redeployed |
| [Issue 2828 live check, revision 337 (2026-12-04)](./research/2026-12-04-issue-2828-live-337-evidence.md) | Why a passing draft omitted 24 hours, replacement rule, gap-check question wording, stray file, per-criterion table |
| [Issue 2828 live check, revision 338 (2026-12-04)](./research/2026-12-04-issue-2828-live-338-evidence.md) | Why every Awaab's Law answer became decision_rule, user-turn timescale request, meter alert cause, per-criterion table |
| [Issue 2736 live verification of revision 0000314](./research/issue-2736-live-verify2-2026-12-03.md) | Live chat, App Insights and staff grounding (0 of 6) check, general-plus-case withholds, local fix, per-criterion table |
| [Issue 2736 live verification of revision 0000315](./research/issue-2736-live-verify3-2026-12-03.md) | Live case chat, Read saved document, App Insights and staff grounding (0 of 6) check, isolation-withheld cause analysis, per-criterion table |
| [Issue 2736 live verification of revision 0000316](./research/issue-2736-live-verify4-2026-12-03.md) | Safety question still withheld, gate diagnostic lost to log redaction and made redaction-safe, staff grounding 0 of 6 |
| [Issue 2736 live verification of revision 0000317](./research/issue-2736-live-verify5-2026-12-03.md) | Gate tokens name the colliding field, role-label fix without weakening isolation, staff grounding routing cause |
| [Issue 2736 SG-003 local reproduction and fix](./research/issue-2736-sg003-local-2026-12-03.md) | Real-model replay of the unsupported-status withhold on the BSI overview question, answer-shaping fix, typed citation metadata already in the live reply |
| [Issue 2736 alert endpoint 503 on the live demo](./research/issue-2736-alert503-2026-12-03.md) | The write-lock timeout behind GET /api/law/alerts 503 triplets, the read-only schema check fix and per-criterion table |
| [Issue 2736 live verification of revision 0000320](./research/issue-2736-live-verify8-2026-12-03.md) | Alert 503 gone as the test user, chat, briefing and span checks, assistant GET routes read without the write lock, per-criterion table |
| [Issue 2736 withhold diagnostic and typed citation metadata](./research/issue-2736-withhold-diag-2026-12-03.md) | Live SG-005 probe on revision 0000321, content-free withhold diagnostic, typed reference block on citations, per-criterion table |
| [Issue 2736 isolation gate collision on an ordinary upload reason](./research/issue-2736-isolation-reason-2026-12-03.md) | Live regression on 0000322/0000323, colliding value `review`, narrow gate fix, per-criterion table |
| [Issue 2736 live proof on revision 0000346](./research/2026-12-04-issue-2736-live-r346.md) | Model path proven, safety-questions routing fix, per-criterion table |
| [Issue 2736 live probe of new phrasings](./research/2026-12-06-issue-2736-live-r358.md) | Five held cases, new safety phrasings, routing widening, per-criterion table |
| [Issue 2767 live proof and multi-replica defect](./research/issue-2767-live-2026-12-03-r2.md) | Live seed of Aadi Kapoor's cases (670 cases, 40% gaps), live automatic analysis, the multi-replica interrupted defect fixed locally, per-criterion table |
| [Issue 2773 evaluation regression and live re-run](./research/2026-12-03-issue-2773-eval-regression.md) | Why the last three evaluations scored below the 21/30 run and seven live re-runs |
| [Issue 2736 withheld over-fire](./research/2026-12-04-issue-2736-withheld-overfire.md) | Why a short adjustment value withheld harmless replies, the matcher fix and the evidence boundary |
| [Issue 2773 live re-run on revision 0000327](./research/2026-12-03-issue-2773-live-r2.md) | Two further live evaluations, remaining isolation withholds, provenance label fix, per-criterion table |
| [Issue 2773 live proof on revision 0000329](./research/2026-12-03-issue-2773-live-r3.md) | Log proof that the gap.source withhold is gone, remaining withholds and per-criterion table |
| [Issue 2773 live re-run on revision 0000344](./research/2026-12-04-issue-2773-live-r4.md) | Two further live evaluations, identified invoice status and route withholds, closed workflow label fix and per-criterion table |
| [Issue 2773 live pass r6 on revision 0000370](./research/2026-12-07-issue-2773-live-r6.md) | Six-question live evaluation (5 of 6 passed), live removal proof for invoice, route and document source withholds, closed commitment status fix, per-criterion table |
| [Anonymous protected API 401 proof (#2310)](./research/2026-11-25-issue-2310-anonymous-api-401-proof.md) | Existing tests for 401 on browser-style anonymous API requests and Entra page redirect pass locally (45 tests); live demo app redirects anonymous API requests at the platform layer, unproven live |
| [Capstone pitch Tokenomics status, eighth pass (#435)](./research/capstone-pitch-435-live-2026-11-23c.md) | Stale "batch not run" wording fixed in the spoken script and Q&A brief, computed timing check, criterion 3 tick still unsupported | 2026-11-23 |
| [Five assistants live demo evidence (#107)](./research/issue-107-live-assistants-evidence-2026-11-18.md) | Two unticked criteria: independent-worker revocation, restart and allowance races proven on local disposable SQL Server 2022 (7 tests) plus SQLite proxies; live demo denies all five assistants with no provider call, approved-release and delivered-build criterion unproven (OQ-017 approver gap) |
| [Five assistants live demo re-verification (#107)](./research/issue-107-live-r2-assistants-evidence-2026-11-18.md) | Second pass with raw output: 7 MSSQL 2022 race and revocation tests, 80 SQLite proxy tests, read-only live probe showing default-off and no tokens; approved-release and delivered-build criterion still unproven |
| [Five assistants live demo re-verification, third pass (#107)](./research/issue-107-live-r3-assistants-evidence-2026-11-18.md) | ACR is private so no older image can be pulled; same-image restart (revision 0000032) kept denial and the SUS-1 suspension with zero tokens; SUS-1 origin traced; both criteria stay unticked. Docs only. |
| [Five assistants live demo re-verification, fifth pass (#107)](./research/issue-107-live-r5-assistants-evidence-2026-11-23.md) | Regression tests: old image cannot reactivate a suspended release; expired release stays denied after restart; actual SQL Server run |
| [Five assistants live demo re-verification, ninth pass (#107)](./research/issue-107-live-r9-criteria-2026-11-23.md) | Live revision 0000058 observation and test rerun; one criterion proven, one unproven for the demo |
| [Issue 107 root cause of no-new-proof re-verification and process-level mismatch tests (#107)](./research/issue-107-live-r10-root-cause-2026-11-24.md) | Why repeated live checks add nothing; separate-process model, data and provenance mismatch tests, run on SQLite and disposable SQL Server |
| [Issue 107 separate-process schema and registry mismatch tests (#107)](./research/issue-107-live-r11-schema-registry-2026-11-24.md) | Last two bound release fields moved in separate processes; SQLite and disposable SQL Server runs; per-criterion table |
| [Issue 107 separate-process provider, endpoint and deployment tests and live gate proof (#107)](./research/issue-107-live-r12-endpoint-deployment-2026-11-25.md) | Three more bound fields moved in separate processes; SQLite and disposable SQL Server runs; read-only live denial proof; per-criterion table |
| [Issue 107 capped real-AI acceptance harness, prepared and not run (#107)](./research/issue-107-live-r13-real-ai-harness-2026-11-25.md) | Fail-closed dry-run harness and eight offline tests for the owner-capped five-assistant batch; no tokens spent; both open criteria remain unproven |
| [Issue 107 demo release records recorded, capped batch blocked (#107)](./research/issue-107-live-r14-release-records-2026-11-25.md) | Five actual release records in force on the demo API; harness admission shape fixed; zero tokens spent because the AI account is private-endpoint only |
| [Issue 107 measured real-AI tokens from inside the demo environment (#107)](./research/issue-107-live-r15-in-environment-real-ai-2026-11-25.md) | The capped batch ran inside the demo API replica: 258 measured tokens across all five assistants, no estate change; older-image criterion still unproven |
| [Five assistants live demo re-verification, fourth pass (#107)](./research/issue-107-live-r4-assistants-evidence-2026-11-23.md) | Actual SQL Server 2022 run of the release, restart and old-image tests: 95 OK, 0 skipped; live revision 0000055 read-only; approved-release criterion stays unproven |
| [Five assistants first unmet criterion, actual SQL coverage (#107)](./research/issue-107-live-r4-criteria-2026-11-19.md) | Mismatch and allowance race tests now run on actual SQL Server; composite old-image-after-mismatch test added; second criterion unproven. |
| [Five assistants sixth pass, per-criterion table (#107)](./research/issue-107-live-r6-criteria-2026-11-19.md) | Fresh targeted run (95 tests OK on SQLite); criterion 1 proven for the demo, criterion 2 needs a human release record. |
| [Five assistants seventh pass, per-criterion table (#107)](./research/issue-107-live-r7-criteria-2026-11-21.md) | Re-run at head on actual SQL (95 and 139 tests OK); criterion 1 proven for the demo, criterion 2 needs a human release record. |
| [Five assistants eighth pass, per-criterion table (#107)](./research/issue-107-live-r8-criteria-2026-11-21.md) | Re-run at head 0c497160e on actual SQL (95 and 139 tests OK); criterion 1 proven for the demo, criterion 2 needs a human release record. |
| [Issue 350 live pass 2, ten criteria (#350)](./research/issue-350-live-r2-criteria-2026-11-21.md) | Signed-in staff and read-only Azure evidence: baseline of 980 cases and AI deployment now present; time capture gating proven for the demo; edge 302, law store, photo, licensed map and digest blobs unproven. |
| [Issue 350 live pass 5, ten criteria (#350)](./research/issue-350-live-r5-2026-11-22.md) | Signed-in staff and read-only Azure evidence: law store now configured but unseeded (4 cards, 0 sources), digest blobs listable, jobs healthy; edge 302, photo, release authority and second-role results still unproven. No source or estate change |
| [Issue 350 criterion 1 edge probe tool (#350)](./research/issue-350-live-r7-2026-11-23.md) | New `tools/check-edge-anonymous-401.py` run live: browser-style anonymous API requests still get 302 at the edge |
| [Issue 350 criterion 1 live re-probe and Easy Auth guard (#350)](./research/issue-350-live-r8-2026-11-23.md) | Edge still 302 for browser-style API requests; new test forbids any `/api` Easy Auth exemption |
| [Issue 350 live pass 9 (#350)](./research/issue-350-live-r9-2026-11-23.md) | Per-criterion re-measurement on revision 0000058; GET /api/assistants lock-busy 503 fixed to answer Retry-After and log its cause |
| [Issue 350 live pass 6, ten criteria (#350)](./research/issue-350-live-r6-2026-11-23.md) | Revisions 0000054 and 0000026 re-probed: behaviour unchanged, audit job proves digest verification (explains `digests_checked` 0), edge 302, photo, law seeding, release authority and second-role results still unproven. No source or estate change |
| [Case chat citation and refusal gates, live (#216)](./research/eval-gates-live-216-2026-11-18.md) | Graded and adversarial 30-prompt run of the live demo case chat: refusals 10 of 10, citations valid 7 of 7 on the model path, but only 9 model calls available (demo meter); per-criterion status, adverse evidence and spend overshoot disclosed | 2026-11-18 |
| [Case chat gates re-check, live (#2124)](./research/issue-2124-live-2026-11-23.md) | Live refusals 10 of 10 with zero model calls, local gate tests, per-criterion status; production ownership owner-gated | 2026-11-23 |
| [Issue 117 scan before availability (demo)](./research/issue-117-scan-before-availability-live-2026-11-19.md) | Mechanism proven by 69 passing tests; real malware engine unproven for the demo; nothing ticked. |
| [Epic 113 Azure platform audit with live read (#113)](./research/issue-113-epic-audit-live-2026-11-18.md) | Per-criterion table for the three epic criteria (none tickable for the demo), per-child roll-up of unticked criteria into demo-provable gaps and production-only items, and a GET-only read of the demo; nothing ticked. |
| [Epic 113 first unmet demo criterion recheck (#113)](./research/issue-113-first-unmet-demo-criterion-2026-11-19.md) | Live recheck of the three epic criteria on 2026-11-19: criterion 1 (#440 checkpoint) is the first unmet and is not a code item, so no source changed; 7 of 8 children open |
| [Epic 113 child disposition audit (#113)](./research/issue-113-child-disposition-live-2026-11-20.md) | Per-criterion and per-child disposition on 2026-11-20 (four of eight children closed, three with criteria moved to deferral issues); guarded by `tools/test_epic_113_child_disposition.py`; nothing ticked |
| [Epic 113 live recheck (#113)](./research/issue-113-epic-recheck-live-2026-11-21.md) | Per-criterion proven or unproven result for the three epic criteria on 2026-11-21, with a read-only live posture probe of resource group `ama`; no defect found, nothing ticked |
| [Epic 113 production-claim guard (#113)](./research/issue-113-production-claim-guard-2026-11-23.md) | Regression test that fails on unqualified production-readiness wording in shipped source, plus the per-criterion result for 2026-11-23 |
| [Epic 149 first unmet demo criterion recheck (#149)](./research/issue-149-first-unmet-demo-criterion-2026-11-19.md) | Live recheck of the four UX epic criteria on 2026-11-19: criterion 1 (#440 checkpoint) is the first unmet and is not a code item, so no source changed; #153, #154, #155 open |
| [Epic 149 law viewer reflow defect and fix (#149)](./research/issue-149-law-viewer-reflow-2026-11-23.md) | Measured 320 px reflow failure of provision text on the law viewer (scrollWidth 2772 against 320), the scoped style fix, regression test and per-criterion status |
| [Epic 149 map tile-note check locator fix (#149)](./research/issue-149-map-check-locator-2026-11-23.md) | Stale adjacent-sibling selector failed the map tile status check against a correct page; fix, tests, live desktop render and per-criterion status |
| [Epic 136 Bicep infrastructure audit with live read (#136)](./research/issue-136-live-20261118T1638Z-2026-11-18.md) | Four epic criteria and six open children with proven and unproven status, plus a read-only live probe of the demo group; nothing ticked, evidence folder retained. |
| [Key Vault lifecycle demo criteria recheck (#142)](./research/issue-142-live-20261119T1418Z-2026-11-19.md) | Read-only probe; rotation test and scheduled access review stay unproven, nothing ticked. |
| [Epic 136 criteria audit, fresh (#136)](./research/issue-136-live-20261119T0945Z-2026-11-19.md) | Per-criterion table; first unmet criterion is the #440 checkpoint, not closable by code; read-only live probe, nothing ticked. |
| [Epic 104 bounded AI audit with live read (#104)](./research/issue-104-epic-audit-live-2026-11-18.md) | Per-criterion table for the five epic criteria (two unmet, three consistent), exact remaining demo gaps for #107, #108, #164 and #216 by class, and a fresh read-only probe of the demo; nothing ticked | 2026-11-18 |
| [Epic 104 criteria recheck (#104)](./research/issue-104-criteria-recheck-live-2026-11-19.md) | Per-criterion proven/unproven table; first unmet criterion (#440 checkpoint) is not a code deliverable; invariant suite 27 tests OK. |
| [Epic 93 finance and funding audit with live read (#93)](./research/issue-93-epic-audit-live-2026-11-18.md) | Per-criterion table for epic 93 (criteria 1 and 2 unmet, criterion 3 consistent), the remaining #96 schema-approval gap, production-only items, a read-only probe of the demo and 269 offline tests; nothing ticked |
| [Epic 93 first unmet criterion re-check (#93)](./research/issue-93-first-unmet-criterion-live-2026-11-19.md) | Fresh 269-test offline run, read-only live finance probe, BRD identifier mismatch in the issue body and a per-criterion proven and unproven table; no source change |
| [Epic 93 child closure re-check (#93)](./research/issue-93-child-closure-live-2026-11-20.md) | All four children closed (#96 remainder deferred to #2140), so C2 is proven; C1 stays unproven; read-only evidence, test-pinned |
| [Epic 93 criteria re-check at head 9c3fe9dcb (#93)](./research/issue-93-criteria-recheck-live-2026-11-21.md) | Fresh 270-test offline run, signed-in read-only finance probe and issue states; C2 and C3 proven, C1 unproven for owner and review reasons; no source change |
| [Epic 93 criteria re-check at head 3a18e32175 (#93)](./research/issue-93-criteria-recheck-live-2026-11-23.md) | Live read-only finance probe, a provenance-register regression found by a finance test and fixed, 284 tests OK; C1 unproven for owner and review reasons |
| [Epic 104 criteria re-check at head 981aa6aaf (#104)](./research/issue-104-criteria-recheck-live-2026-11-21.md) | #164 and #216 now closed; #108 quota headroom still empty; 59 offline tests, read-only Azure deployment check and per-criterion table; C1 and C2 unproven; no source change |
| [Epic 100 criteria re-check at head c703a24a1 (#100)](./research/issue-100-live-criteria-recheck-2026-11-21.md) | Signed-in read-only probe of the live AI consumption economics card (denominators, Unknown costs) plus 301 focused tests; C2 proven, #440 criterion unproven; no source change |
| [Nine-epic stabilization checkpoint evidence (#2301)](./research/issue-2301-stabilization-checkpoint-live-2026-11-23.md) | Read-only live demo probe, 34 epic audit tests and 464 focused tests behind the 2026-11-23 evidence-pack checkpoint; epic links, ticks and closures unproven |
| [Closure-push checkpoint evidence (#440)](./research/issue-440-closure-push-live-2026-11-24.md) | Local suites, read-only live demo and IoT telemetry probe behind the 2026-11-24 evidence-pack section; per-epic ready-or-gap table for epics 81, 89, 93, 109 and 113 |
| [Epics 73, 149 and 157 closure checkpoint evidence (#73)](./research/issue-73-149-157-closure-checkpoint-live-2026-11-24.md) | 574 local tests and a read-only signed-in live probe behind the extended per-epic closure table; each unticked box listed with its reason; nothing ticked or closed |
| [Issue 2192 sensor consent checkbox (#2192)](./research/issue-2192-live-2026-11-21.md) | Resident grant and withdraw checkbox, audit row, employee withheld state; proven locally with Playwright, live deploy unproven |
| [Issue 2192 live proof round 2 (#2192)](./research/issue-2192-live-r2-2026-11-21.md) | Live resident checkbox proof, home key mismatch with the employee view, fix and per-criterion table |
| [Issue 2192 live proof round 3 (#2192)](./research/issue-2192-live-r3-2026-11-22.md) | Resident image rolled to revision 0000021; employee state follows the resident consent choice live; per-criterion table |
| [Issue 2192 live proof round 4 (#2192)](./research/issue-2192-live-r4-2026-11-22.md) | Resident revision 0000024: employee sensor state follows the resident consent choice live; map and AI chat label recheck; per-criterion table |
| [Issue 2601 live proof (#2601)](./research/issue-2601-live-2026-12-01.md) | Resident sensor-sharing opt-in returns 200 on revision 0000039, shows on the employee Home sensors tab and reverts to consent-withheld; one transient busy 503 during a concurrent deploy explained |
| [Issue 2257 employee map fetch failure (#2257)](./research/issue-2257-mapfetch-live-2026-11-22.md) | Live probe, replica churn correlation and client retry proof; per-criterion table |
| [Issue 2257 verify-fixed on revision 0000053 (#2257)](./research/issue-2257-verify-live-2026-11-22.md) | Re-verification that the deployed demo recovers from a dropped map read; per-criterion table |
| [Issue 2257 live comparison on revision 0000054 (#2257)](./research/issue-2257-live-2026-11-23.md) | Dropped-connection recovery proven; a server 500 on fresh sessions found; sensor overlay hardening; per-criterion table |
| [Issue 2257 map retry control and re-probe on revision 0000055 (#2257)](./research/issue-2257-retry-control-2026-11-23.md) | Visible retry button and bounded redraw; 8 of 8 fresh sessions loaded; per-criterion table |
| [Issue 2302 AI consumption economics in the management view (#2302)](./research/issue-2302-ai-economics-live-2026-11-23.md) | Live Overview card on revision 0000055, focused Unknown-not-zero tests, per-criterion table |
| [Issue 2303 chat golden file in the API image (#2303)](./research/issue-2303-chat-golden-image-2026-11-23.md) | Local container reproduction and fix, contract test, per-criterion table |
| [Issue 2312 frozen evaluation harness (#2312)](./research/issue-2312-eval-harness-2026-11-30.md) | Standalone manifest schema, synthetic example and offline runner; per-criterion proven table |
| [Issue 2600 release records, role decision and OTLP spans (#2600)](./research/issue-2600-release-records-live-2026-11-30.md) | Live admission needs a named approver; role decision; spans proven; per-criterion table |
| [Issue 2599 proposals listing holds the write lock (#2599)](./research/issue-2599-listing-write-lock-live-2026-12-01.md) | Live re-check on revision 0000271 (59 s proposals, rai-metrics still blocked), lock-holding read fixed locally; per-criterion table |
| [Issue 2599 proposals listing consent reads (#2599)](./research/issue-2599-proposals-listing-consent-reads-2026-12-01.md) | Per-task sensor consent reads found as the remaining listing cost; local query-counter proof (615 to 225 statements) and fix; live seconds unproven; per-criterion table |
| [Issue 2599 listing stage timing and batched reads (#2599)](./research/issue-2599-proposals-listing-stage-timing-batched-reads-2026-12-01.md) | Span-only stage timing and batched task, staff, case and history reads (225 to 123 statements); live seconds unproven; per-criterion table |
| [Issue 2599 listing views stage CPU profile (#2599)](./research/issue-2599-views-stage-cpu-profile-2026-12-01.md) | cProfile of the seeded listing, registry rebuild and per-task visibility recomputation fixed (988k to 332k calls); live seconds unproven; per-criterion table |
| [Issue 2599 listing views SQL round trips (#2599)](./research/issue-2599-views-stage-sql-roundtrips-2026-12-01.md) | Statement census at 46 cases (753 to 27 local), set-based case, clock and sensor reads, regression test; live seconds unproven; per-criterion table |
| [Issue 2599 live-size profile of the listing (#2599)](./research/issue-2599-realistic-profile-2026-12-01.md) | 50-task, 46-case synthetic dataset, cProfile hot function (out-of-scope visibility scan, 1.76 to 0.47 s), span-only sub-stages, regression tests; live seconds unproven; per-criterion table |
| [Issue 2599 live re-measure on revision 0000279 (#2599)](./research/issue-2599-live-remeasure-0000279-2026-12-01.md) | Six live proposals calls 2.10 to 2.45 s, `listing.views.*` span timings (visibility 69 percent), rai-metrics still blocked at 13,664; per-criterion table |
| [Issue 2599 rai-metrics 24 h window cleared (#2599)](./research/issue-2599-rai-metrics-24h-window-2026-12-01.md) | Live polling of rai-metrics from blocked (13,664) to counted (9,547 at 09:37 UTC), rendered 24 h table on #/ai-observability, final per-criterion table |
| [Issue 2599 SQL write-lock retry storm (#2599)](./research/issue-2599-sql-write-lock-retry-storm-2026-12-01.md) | Worker and scanner back-off, bounded requeue, agents standby explained; per-criterion table with live items unproven |
| [Issue 2600 live provisioning, quarantine defect and spans (#2600)](./research/issue-2600-live-provisioning-2026-12-01.md) | Releases found in force, all four tasks dispatch, results quarantined by open suspension despite owner override; fix and per-criterion table |
| [Issue 2710 employee chat UX proof (#2710)](./research/issue-2710-chat-ux-2026-12-02.md) | Local Playwright proof of shorter sources, header controls, clear-on-send and the icon close button; live Azure unproven |
| [Issue 2739 General chat trace identity (#2739)](./research/issue-2739-general-trace-2026-12-02.md) | Live App Insights query, span attribute eviction root cause, fix and tests; live post-fix trace unproven |
| [Issue 2739 live re-check 2026-12-04 (#2739)](./research/2026-12-04-issue-2739-live-recheck.md) | App Insights re-check on image 185285d3a, 429 fix confirmed, write-lock settlement defect fixed locally, per-criterion table |
| [Issue 2739 live re-check 2026-12-07 (#2739)](./research/2026-12-07-issue-2739-live-recheck.md) | App Insights re-check on revision 0000370, hold-cluster triggers, not-sent settlement fix, per-criterion table |
| [Issue 2701 demo profile gates (#2701)](./research/issue-2701-demo-bypassed-gates.md) | Gates that blocked demo features, demo release admission with a named placeholder owner, bypass table with post-demo customer decisions |
| [Issue 2600 post-deploy live re-check (#2600)](./research/issue-2600-live-postdeploy-2026-12-01.md) | Quarantine fix deployed on 0000271; funding draft and Read with AI show model text; briefing withheld by role; priority fails validation; spans; per-criterion table |
| [Issue 2782 live baseline apply (#2782)](./research/issue-2782-live-apply-2026-12-03.md) | Live demo SQL fix of 0031, 0029 and the sensor cohort, before and after, per-criterion proof (synthetic) |
| [Issue 2782 final live baseline cycle (#2782)](./research/issue-2782-final-live-2026-12-03.md) | Check, reset dry run, apply and re-check on revision 0000331, receiver failure diagnosis, per-criterion proof (synthetic) |
| [Issue 2785 grant-blocked figure (#2785)](./research/issue-2785-grant-blocked-figure-2026-12-03.md) | Definition, local evidence and per-criterion table for the "GBP X of grant blocked by N homes" tile (synthetic) |
| [Issue 2785 live proof (#2785)](./research/2026-12-04-issue-2785-live-research.md) | Live read and screenshot of the grant-blocked tile, with proven and unproven criteria |
| [Issue 2770 demo regulatory alerts (#2770)](./research/issue-2770-live-2026-12-03.md) | Live evidence that no alert shows, the four gates behind it, the plain panel proof and a per-criterion table (synthetic demo) |
| [Issue 2770 alerts live recheck on revision 329 (#2770)](./research/issue-2770-live-r2-2026-12-03.md) | Read-only live recheck of the alert gates, plain panel proof and per-criterion table (synthetic demo) |
| [Issue 2600 priority validation class and live re-check, round 2 (#2600)](./research/issue-2600-live-round2-2026-12-01.md) | Revision 0000284 re-check, priority rejection has no content-free cause, new `validation_failure` code, per-criterion table |
| [Issue 2600 priority citation defect and live re-check, round 3 (#2600)](./research/issue-2600-live-round3-2026-12-01.md) | Live `no_cited_items` on revision 0000290, priority prompt lacked citable labels, local fix, per-criterion table |
| [Issue 2310 anonymous API 401 on revision 0000072 (#2310)](./research/issue-2310-live-2026-11-25-r72.md) | Code and tests pass; live browser-style API calls get 302 from platform auth; per-criterion table |
| [Issue 2303 live rerun (#2303)](./research/issue-2303-live-2026-11-23/README.md) | Live 500 on revision 0000057, per-criterion table |
| [Issue 2303 report latency profile and fix (#2303)](./research/issue-2303-report-latency-2026-11-25.md) | Handler profile, evaluation cache, local proof, per-criterion table |
| [Issue 2303 report latency on revision 0000073 (#2303)](./research/issue-2303-live-2026-11-25-r73.md) | Live cold and warm probe still 70 to 87 s; cost located in live_report; per-case-set memo fix, not deployed |
| [Issue 2257 third live re-probe and overlay cause tag (#2257)](./research/issue-2257-live-r3-2026-11-23.md) | 10 of 10 fresh sessions loaded on revision 0000055; overlay warning now names a lock cause; per-criterion table |
| [Issue 2257 SQLSTATE in the map overlay warning (#2257)](./research/issue-2257-live-r5-2026-11-23.md) | Overlay warning records the driver SQLSTATE for non-lock failures; per-criterion table |
| [Issue 2257 map redraw after a gateway failure (#2257)](./research/issue-2257-live-r6-2026-11-23.md) | A gateway page after the read retries gets the map's one automatic redraw; per-criterion table |
| [Issue 2309 seeded critical-defect gate harness evidence (#2309)](./research/issue-2309-seeded-defect-gate-harness-2026-11-23.md) | Existing #223 harness proven against five criteria by 6 passing tests; no source change |
| [Issue 2310 anonymous protected API 401 (#2310)](./research/issue-2310-anon-401-live-2026-11-23.md) | Code and tests already return 401; deployed edge returns 302, per-criterion table |
| [Issue 2310 live re-proof on revision 0000067 (#2310)](./research/issue-2310-live-r67-2026-11-24.md) | Auth suites 93 OK; edge still 302 for anonymous API, page redirect proven, per-criterion table |
| [Issue 2311 per-task data contracts (#2311)](./research/issue-2311-task-contracts-2026-11-23.md) | Contract per AI task enforced before prompt build, tests, per-criterion table |
| [Issue 2618 gap check with Microsoft-Decision-1.1 (#2618)](./research/issue-2618-gap-check-2026-11-30.md) | Decision deployment, `gap_check` task, live client call, incident disclosure, per-criterion table |
| [Issue 2311 live-run evidence (#2311)](./research/issue-2311-live-evidence-2026-11-30.md) | Contract required for registration; criteria re-proven for the demo |
| [Issue 2619 live chat spend-held (#2619)](./research/issue-2619-live-chat-spend-held-2026-11-30.md) | Real hold reason read from live SQL, validator fix, deployment and live chat proof |
| [Issue 2829 demo AI meter (#2829)](./research/issue-2829-meter-isolation-2026-12-04.md) | What filled the meter, the headroom check and unapplied owner change requests |
| [Issue 2618 gap check (#2618)](./research/issue-2618-gap-check-2026-11-30.md) | Decision 1.1 gap_check design, live probe tokens and per-criterion result (PR #2622) |
| [Decision 1.1 in the capstone deck (#2623)](./research/issue-2623-decision-deck-2026-11-30.md) | Right-model-for-the-task point on B27, B26 and the pitch pages; per-criterion proof |
| [Issue 2304 assistants forecast did not answer on live data (#2304)](./research/issue-2304-forecast-live-2026-11-23.md) | Live 200 s hang reproduced, statement-count profile, bulk-read fix with a 10 s named state; live re-check blocked by the private registry; per-criterion table |
| [Issue 2599 assistant event flood and write-lock contention (#2599)](./research/issue-2599-retry-storm-live-2026-11-30.md) | Live event-kind query, local reproduction, scan and worker fix, standby explanation; per-criterion table with unproven live items |
| [Issue 2304 forecast live re-proof on revision 0000064 (#2304)](./research/issue-2304-live-r64-2026-11-24.md) | Live forecast timings (named state or 200 within 10 s, one 27 s outlier), briefing, AI report and retention, per-criterion table |
| [Issue 2304 forecast still 503 on revision 0000061 (#2304)](./research/issue-2304-live-2026-11-24.md) | Live 503 after 10 to 17 s explained (clock started after the connection, work discarded on timeout); background job with a last-good stale answer; per-criterion table |
| [Issue 2313 what-if workflow and PR image build (#2313)](./research/issue-2313-what-if-live-2026-11-23.md) | Existing infra-plan.yml covers what-if; new credential-free versioned image build; per-criterion table |
| [Issue 2205 AI quality scope (#2205)](./research/issue-2205-live-2026-11-21.md) | Effective Quality scope listing in the assistants registry; source and tests proven, live scope unset and unproven |
| [Issue 2205 live Quality scope proof (#2205)](./research/issue-2205-live-2026-11-22.md) | Effective five-home scope read back from the live registry on revision 0000045; operator-only trigger; model-call authority absent (OQ-017) |
| [Epic 81 safety, consent and lifecycle audit with live form retest (#81)](./research/issue-81-epic-audit-live-2026-11-18.md) | Per-criterion table for the four epic criteria (two unproven), live retest showing form-encoded nomination submissions still return 400 on the deployed image (#1837), and the FULL-tier need for the fix; nothing ticked | 2026-11-18 |
| [Epic 81 audit round 2 (#81)](./research/issue-81-epic-audit-live-r2-2026-11-19.md) | Per-criterion table; the #1837 form fix is on main and passes 8 local tests, the deployed image still predates it; nothing ticked | 2026-11-19 |
| [Epic 81 audit round 3 (#81)](./research/issue-81-epic-audit-live-r3-2026-11-20.md) | All nine children closed, #130 residual deferred to #2117; criterion 2 proven, criterion 1 unproven; checked by tools/test_epic_81_child_disposition.py; nothing ticked | 2026-11-20 |
| [Staff time capture criterion 3 (#120)](./research/issue-120-live-2026-11-19.md) | No code gap; notice approval and audited enabling pass 38 local tests; not exercised on the deployed demo | 2026-11-19 |
| [Issue 1274 release-download audit (#1274)](./research/issue-1274-release-downloads-audit-live-2026-11-18.md) | Per-criterion table: actionlint retrieval delivered and re-verified, criteria 1, 3 and 4 partly proven, AWF 0.28.23 bootstrap open (FULL tier if code needed) | 2026-11-18 |
| [Issue 1274 axe download hardening (#1274)](./research/issue-1274-axe-download-hardening-2026-11-18.md) | src-ci axe-core download now retries and verifies SHA-256 before use; retained 504 logs for 1243, 1271 and 1273 classified | 2026-11-18 |
| [AI evaluation harness live demo evidence (#108)](./research/issue-108-live-demo-evidence-2026-11-18.md) | Per-criterion demo record for the eight unticked criteria: deployed model, version and rate limits confirmed, subscription quota unproven, live app AI report read, offline one-lever comparison tested; no criterion newly tickable | 2026-11-18 |
| [AI evaluation harness audit, live round 2 (#108)](./research/issue-108-harness-audit-live-r2-2026-11-18.md) | Harness rerun (116 tests OK), regional model, version and capacity recheck, and a per-criterion proven or unproven table; subscription quota still unproven |
| [AI evaluation quota headroom confirmed (#108)](./research/issue-108-live-20261124-2026-11-24.md) | Read-only Azure retrieval: served uksouth deployments, versions, capacity and subscription quota rows; region criterion proven for the demo, six others unproven | 2026-11-24 |
| [AI evaluation serving-region record derived from Azure output (#108)](./research/issue-108-live-20261128-2026-11-28.md) | Builder computes quota headroom from raw az output; live uksouth retrieval; region criterion proven for the demo, six others unproven | 2026-11-28 |
| [AI evaluation harness live re-verification, round 3 (#108)](./research/issue-108-live-r3-2026-11-18.md) | Harness rerun (116 OK), quota routes retried (usages empty, Microsoft.Quota unregistered), signed-in live AI report read, manager routes still 403; per-criterion table, no criterion newly tickable | 2026-11-18 |
| [Issue 108 first buildable criterion check (#108)](./research/issue-108-live-20261119-2026-11-19.md) | Fresh Azure deployment and quota re-check, 35 comparison tests pass; no criterion buildable, none newly tickable | 2026-11-19 |
| [Issue 108 serving deployment attestation (#108)](./research/issue-108-live-serving-attestation-2026-11-23.md) | Read-only attestation of the `ca-resident-demo` serving revision and image digest, deployment-name drift test, live capacity correction (resident-mini 10) and rate-limit consistency test; no criterion newly tickable | 2026-11-23 |
| [Entra roles and field-level visibility live demo evidence (#116)](./research/issue-116-live-demo-evidence-2026-11-18.md) | Per-criterion demo record for the four unticked criteria: reason-role enforcement observed for one role, AI refusal observed, document hold and provider payloads not provable live, four boxes stay unticked |
| [Assisted form workspace live demo evidence (#96)](./research/issue-96-live-demo-evidence-2026-11-18.md) | Per-criterion demo record: the deployed demo holds no registered schema and no code path approves one, so criterion 1 stays unticked; the other five rest on offline tests |
| [Standalone nomination forms live demo evidence (#1837)](./research/issue-1837-live-demo-evidence-2026-11-18.md) | Per-criterion record: transport repaired in source by #1878, deployed demo image still lacks the script, new regression and axe evidence, open target-size finding |
| [Standalone nomination forms target-size repair (#1837)](./research/issue-1837-live-demo-evidence-2026-11-19.md) | Per-criterion record: standalone routes page now links the app stylesheet, axe shows zero target-size violations, live write still needs a redeploy |
| [Standalone nomination forms live re-proof (#1837)](./research/issue-1837-live-demo-evidence-2026-11-20.md) | Per-criterion record: live no-write browser proof on the redeployed demo and three axe re-runs; no source change |
| [Standalone nomination forms re-run, run b (#1837)](./research/issue-1837-live-demo-evidence-2026-11-27-b.md) | Fresh unit and axe evidence, a test race fix and an open timeout observation in the read-only nomination check; live writes withheld. |
| [Entra roles and field-level visibility live demo evidence, round 2 (#116)](./research/issue-116-live-r2-evidence-2026-11-18.md) | Second live pass: reason strings absent from exports, proposals, AI report and audit surfaces for the one reason role; second role unobtainable without directory privilege; four boxes stay unticked |
| [Entra roles and field-level visibility live demo evidence, round 3 (#116)](./research/issue-116-live-r3-evidence-2026-11-18.md) | Third live pass: read-only sweep of 88 GET paths for the one reason role finds no reason value; offline role, provider-spy and document tests re-run; four boxes stay unticked |
| [Entra roles and field-level visibility demo evidence, round 4 (#116)](./research/issue-116-live-r4-evidence-2026-11-19.md) | Reason-role set confirmed for the demo; override can no longer grant the contractor the reason; per-criterion table with criteria 2 to 4 unproven. |
| [Container hardening guard fix for Container Apps (#144)](./research/issue-144-live-hardening-fix-2026-11-20.md) | CapInh drop and private scratch directories, local Docker evidence, per-criterion status; live replica receipt not captured. |
| [Container Apps hardening receipt (#144)](./research/issue-144-live-hardening-receipt-2026-11-21.md) | Live throwaway replica under enforced hardening, caps and scratch receipt, demo app state, per-criterion status. |
| [Registry import probe (#144)](./research/issue-144-live-registry-import-probe-2026-11-21.md) | Control-plane import of the fixed agents image into the shared registry denied by its network posture; criteria status unchanged. |
| [Entra roles and field-level visibility provider-boundary evidence, round 5 (#116)](./research/issue-116-live-r5-evidence-2026-11-20.md) | Boundary matrix for the last unticked criterion, a new proactive-path provider spy and the unproven items. |
| [Resilient verified release downloads, live evidence (#1274)](./research/issue-1274-live-evidence-2026-11-21.md) | Failing actionlint and AWF endpoints identified from retained job logs, real actionlint 1.7.7 checksum verification, AWF residue unproven |
| [Resilient verified release downloads, live re-proof (#1274)](./research/issue-1274-live-evidence-2026-11-22.md) | Retained job logs re-read, actionlint 1.7.7 checksum and tests repeated, AWF residue still unproven |
| [Resilient verified release downloads, live re-proof run 3 (#1274)](./research/issue-1274-live-evidence-2026-11-23.md) | Fresh actionlint 1.7.7 checksum and test runs at main 342fad401d with per-criterion table; AWF and new-head hosted CI unproven |
| [Resilient verified release downloads, live re-proof run 4 (#1274)](./research/issue-1274-live-evidence-2026-11-23-run4.md) | Retained job-log lines for the actionlint 504, fresh checksum and test runs at main 5c08bedd8f; AWF and new-head hosted CI unproven |
| [Release download workflow wiring regression (#1274)](./research/issue-1274-live-evidence-2026-11-23-run5.md) | Tools test pinning Source CI to the verified actionlint installer; per-criterion table |
| [Resilient verified release downloads, live re-proof run 2 (#1274)](./research/issue-1274-live-evidence-2026-11-22-run2.md) | Fresh log reads, actionlint 1.7.7 checksum and tests repeated, per-criterion table |
| [Entra roles and field-level visibility recheck, round 6 (#116)](./research/issue-116-live-r6-evidence-2026-11-21.md) | Provider-boundary suites rerun at head, the unrun dispatch test closed, a read-only live 401 probe and the unproven items. |
| [Entra roles and field-level visibility recheck, round 7 (#116)](./research/issue-116-live-r7-evidence-2026-11-22.md) | Provider-boundary suites rerun at head 6fd6e3f838, a read-only live 401 probe and the unproven items. |
| [Entra roles and field-level visibility recheck, round 8 (#116)](./research/issue-116-live-r8-evidence-2026-11-23.md) | Provider-boundary suites rerun at head ac58e5c451, a read-only live 401 probe and the unproven items. |
| [Provider boundary string-size gap, round 9 (#116)](./research/issue-116-live-r9-evidence-2026-11-23.md) | A protection hold masked the size refusal for string input; the shared allowlist now bounds it, with tests. |
| [Provider boundary image data gap, round 10 (#116)](./research/issue-116-live-r10-evidence-2026-11-23.md) | Free text could pass as image data at the shared allowlist; strict base64 now refuses it, with tests. |
| [Provider boundary unencodable text, round 11 (#116)](./research/issue-116-live-r11-evidence-2026-11-23.md) | Lone-surrogate text raised an unlabelled error at the shared allowlist; it is now refused as an input refusal, with tests. |
| [Provider boundary aggregate image size, round 12 (#116)](./research/issue-116-live-r12-evidence-2026-11-23.md) | Many under-cap images passed the shared allowlist with unbounded total size; the decoded total is now capped, with tests. |
| [Provider boundary part count, round 13 (#116)](./research/issue-116-live-r13-evidence-2026-11-24.md) | The part count was unbounded in the shared allowlist; lists above eight parts are now refused, with a test. |
| [Held-out provider input bounds, round 14 (#116)](./research/issue-116-live-r14-evidence-2026-11-24.md) | The held-out Azure OpenAI provider sent prompts without the shared allowlist; it now refuses before any request, with a test. |
| [Data protection, retention and rights live demo evidence (#121)](./research/issue-121-live-data-protection-evidence-2026-11-18.md) | Per-criterion demo record for the eight unticked criteria: live register, model location and retention settings read; deployed register older than source; approvals deferred to #1906 to #1908 |
| [Data protection criteria re-observation (#121, 2026-11-19)](./research/issue-121-live-20261119-2026-11-19.md) | Re-check of the six unticked criteria: no source gap; deployed image still predates the register fields; owners and approvals production-only |
| [Data protection criteria live re-check (#121, 2026-11-22)](./research/issue-121-live-recheck-2026-11-22.md) | Re-check of the six unticked criteria on revision 0000053: deployed-parity gap closed, live document hold and unknown-task refusal shown, criteria 4 and owners production-only |
| [Assistant task data contract enforcement (#121, 2026-11-23)](./research/issue-121-assistant-contract-enforcement-2026-11-23.md) | Declared per-task contract now enforced before assistant provider text is built; permit, worker and execution paths refuse with no provider call; per-criterion table |
| [Map tile provider and accessible list live demo evidence (#119)](./research/issue-119-live-map-evidence-2026-11-18.md) | Per-criterion demo record: deployed public OSM tile provider, policy re-read, list alternative, keyboard and tile-failure proofs; no screen reader run, no licensed provider |
| [Map tile provider and accessible list live demo evidence, second run (#119)](./research/issue-119-live-r2-map-evidence-2026-11-18.md) | Repeat live proof of the deployed OSM provider, list alternative and keyboard path; vendor pages re-read; production-only items separated; no screen reader run, no licensed provider |
| [Map tile provider and accessible list live demo evidence, fourth run (#119)](./research/issue-119-live-r4-map-evidence-2026-11-18.md) | Fresh live probe, full re-read of the OSMF tile policy and copyright page; demo provider terms proven, licensed provider and screen reader run unproven; production-only items listed |
| [Chat grounding and human-review boundaries live demo evidence (#164)](./research/issue-164-live-chat-grounding-evidence-2026-11-18.md) | Per-criterion demo record for the five unticked criteria: task registered and disabled, thresholds proposed not approved, three live asks answered by rules with zero model calls, human exercises and approvals unproven |
| [Chat grounding live demo evidence, second pass (#164)](./research/issue-164-live-chat-grounding-evidence-r2-2026-11-18.md) | Chat widget driven in Playwright with grounded, abstention, approve, diagnose, consent, contact and injection asks; raw output and labelled screenshots retained; refusal routes shown for three asks; contact ask fell back without a refusal route; criteria 1, 2 and 4 partly proven, 3 unproven |
| [Chat grounding live demo audit, third pass (#164)](./research/issue-164-live-chat-grounding-evidence-r3-2026-11-18.md) | Re-run of the live widget probe and registry read on the same revision; unchanged findings, per-criterion table and production-only items |
| [Chat contact refusal gap fix (#164)](./research/issue-164-contact-refusal-gap-2026-11-18.md) | Send-style resident-contact asks now refused with the workflow route; tests, per-criterion table |
| [Chat grounding fourth demo re-check (#164)](./research/issue-164-live-20261119T0909Z-2026-11-19.md) | No unticked criterion is code-satisfiable for the demo; per-criterion table |
| [Chat grounding fifth demo re-check (#164)](./research/issue-164-live-20261119T134556Z-2026-11-19.md) | Fresh registry, test and read-only Azure evidence; no unticked criterion is code-satisfiable; per-criterion table |
| [Chat grounding fifth demo re-check (#164)](./research/issue-164-live-r6-2026-11-19.md) | No unticked criterion is code-satisfiable for the demo; registered, disabled, thresholds unapproved |
| [Chat grounding live demo audit, fourth pass (#164)](./research/issue-164-live-20261118T1707Z-2026-11-18.md) | Fourth live re-run on revision 0000032: registry, status, seven widget asks with screenshots, 54 offline tests; per-criterion table unchanged, no criterion newly tickable |
| [Employee loading feedback and Today's briefing live demo evidence (#531)](./research/issue-531-live-demo-evidence-2026-11-18.md) | Per-criterion demo record for the unticked live-verification criterion: loading shell, per-panel feedback, briefing labels, sources, review wording and axe observed on the live build; cold start, retry and unverified output simulated in the browser; no review recorded; live app.js and style.css behind main |
| [Employee loading feedback and Today's briefing live re-verification, second pass (#531)](./research/issue-531-live-r2-2026-11-18-note.md) | Adds a replica-poll cold-start attempt, parity re-check and a recorded UI reject; per-criterion proven and unproven table |
| [Conversational assistant experience live demo evidence (#159)](./research/issue-159-live-chat-experience-evidence-2026-11-18.md) | Per-criterion demo record for the unticked keyboard, announcement and screen-reader criterion: keyboard operation and live-region announcements proven on the live panel, screen-reader testing deferred |
| [Per-user chat epic live re-verification (#157)](./research/issue-157-live-chat-epic-recheck-2026-11-18.md) | Per-criterion verdicts for the two open epic criteria, fresh live chat status, thread isolation, break-glass refusal and audit probes on revision 0000032, and the owner and process blockers |
| [Per-user chat epic live criteria check (#157), 2026-11-19](./research/issue-157-live-criteria-2026-11-19.md) | Per-criterion verdicts for the open epic criteria, live revision state and the cut-over guard violation fixed in this index | 2026-11-19 |
| [Per-user chat epic criteria recheck (#157), 2026-11-19](./research/issue-157-criteria-recheck-live-2026-11-19.md) | Fresh gh state and per-criterion proven or unproven table; both open criteria need owner or pull request actions |
| [Per-user chat epic live criteria proof (#157), 2026-11-21](./research/issue-157-live-criteria-2026-11-21.md) | Fresh live chat probe, 158 focused local tests and a per-criterion table; both open criteria stay unproven |
| [Per-user chat epic case scoping at thread creation (#157), 2026-11-23](./research/issue-157-case-scoping-2026-11-23.md) | Core start_thread now refuses hidden or missing cases alike; regression test and per-criterion verdict |
| [Per-user chat epic retention enforcement and live recheck (#157), 2026-11-24](./research/issue-157-retention-enforcement-live-2026-11-24.md) | Live probe, lazy retention sweep and live-only memory limit fixed in core, and a per-criterion verdict |
| [Upload scan gate proof (#117), 2026-11-24](./research/issue-117-upload-scan-proof-2026-11-24.md) | Tests and a live Defender for Storage upload run showing uploads are unavailable until scanned clean; one open 500 on a later read |
| [Assistive-technology, consent and Fluent/WCAG acceptance live demo evidence (#619)](./research/issue-619-live-at-consent-evidence-2026-11-18.md) | Per-criterion demo record: keyboard, axe, zoom-equivalent reflow and the synthetic resident consent journey proven on the live demo; person-run screen reader, zoom and real-resident criteria stay production-only |
| [Assistive-technology, consent and Fluent/WCAG live demo re-proof (#619, 2026-11-22)](./research/issue-619-live-at-consent-evidence-2026-11-22.md) | Re-run after the web redesigns: axe, keyboard, reflow and synthetic resident consent hold; new 200 percent text probe finds a cramped resident chat entry area; person-run criteria stay production-only |
| [Assistive-technology, consent and Fluent/WCAG live re-proof on revisions 0000054 and 0000026 (#619, 2026-11-23)](./research/issue-619-live-at-consent-evidence-2026-11-23.md) | Main equals live for these criteria; axe, keyboard, reflow and synthetic resident consent hold; the 200 percent text observation is assessed as not a code gap; person-run criteria stay production-only |
| [Simulator run owner, time limit and budget alert, main versus live (#2127)](./research/issue-2127-run-controls-live-2026-11-23.md) | Per-criterion demo record: owner, 270 second time limit and actual80/forecast100 budget alerts proven; source and live replica timeout drift noted; no code gap |
| [Accessibility, equity and journey ownership live demo evidence (#128)](./research/issue-128-live-equity-evidence-2026-11-18.md) | Per-criterion demo record: aggregate-only measures proven at source level, desktop axe 0 violations on four live surfaces; protocol agreement and person-run testing stay unproven |
| [Accessibility, equity and journey ownership live demo evidence, run 2 (#128)](./research/issue-128-live2-equity-evidence-2026-11-18.md) | Re-run with retained commands and raw output: protocol criterion unproven, aggregate-only proven at source level, desktop axe clean on four live pages |
| [Accessibility, equity and journey ownership live demo evidence, run 3 (#128)](./research/issue-128-live3-equity-evidence-2026-11-18.md) | Run 3: protocol agreement still unproven, aggregate-only proven at source level, resident page confirmed loaded with manual-route wording |
| [Per-year ledger verification test evidence (#114)](./research/ledger-verification/issue-114-per-year-ledger-verification-evidence-2026-11-18.md) | Retained raw run (40 tests OK) proving per-year audit and ledger digest verification before reliance; deployed-image gap noted |
| [Retrofit Operating-Data Exercise Pack](./research/retrofit-synthetic-data/README.md) | Version 2.0.0: fifteen months of constructed operating records for 980 candidate homes. The case presents a professional team aware of bottlenecks but not where they occur. The pack covers the tracker, stage event log, property register, CRM contacts, supplier appointments, safety holds, QA and evidence, grant and finance, capacity, board reports and issues log, with realistic record-keeping imperfections, a data dictionary and a manifest. These records are for the exercise and are not evidence of actual company performance. The answer key and generator are held outside the knowledge base so analysis can stay blind. Stock-to-case link report and synthetic fabric attributes for the 60,000-home stock added; synthetic EPC, survey records and a seeded EPC conflict manifest added (#170); per-user chat and memory test fixtures (personas, threads, memory, isolation and deletion cases) added (#172) | 2026-10-15 |
| [Program Manager Document Workspace Journey](./research/ux/program-manager-document-workspace-journey.md) | Stakeholder-informed JTBD analysis, journey map, accessibility requirements and design handoff for the repository-backed Program Workbench canvas. All behavioural findings remain reported or assumed pending direct user research | 2026-10-02 |
| [Customer Journey Atlas and Company-Role Maps](./research/ux/customer-journeys/customer-journey-atlas.md) | Nine company-role contributions cover employees, professionals, residents/representatives, suppliers and external assurance readers: 28 stage-based maps, two missing subjourneys, motivations/pains/gains and 24 practical/exploratory agent requests with authority, fallback and non-AI comparisons. Snapshot provenance reconciled to Zava naming and current five-assistant operator evidence; no user/benefit validation or authority expansion | 2026-10-14 |
| [Regulatory Literacy for Journey Users and Agents](./research/ux/regulatory-literacy-for-journeys.md) | Dated regulatory-literacy research and agent integration pattern; 2026-10-27 synthetic conflict-referral/usage delta retains human comprehension, approval and cards-only shipment boundaries |
| [Zava Forward Prototype Profile Review](./research/ux/zava-forward-prototype-profile-review.md#screen-backlog-coverage-snapshot-2026-10-18-156) | #156 complete bounded issue inventory, captured 2026-10-18 before 04:13:45 UTC at source/base 2ca6d1c4: 184 issues (139 open/45 closed), 74 individual screen traces, 86 no-screen, 16 aggregate epics and eight explicitly reviewed surface choices. Exact journey/task-flow links or named gaps; all 74 current screen designs NOT SUPPLIED. Original eleven-profile/four-core-flow rows, decisions and Blocked gate preserved. Literal AC1 and design/human/accessibility/content/user acceptance remain open; closed #150 and historical H/engineering E are not approval. Dated delta 2026-11-03: 40 issues created since the snapshot (15 new screen traces, 7 screen-related items with no new design, 18 no-screen), title-level classification, 0 versioned designs supplied | 2026-11-03 Run `python3 tools/check-design-trace.py` for the executable gate state (blocked, 0 of 74 designs supplied) |
| [Zava Forward Prototype Profile Review: demo IoT-to-UI source trace update](./research/ux/zava-forward-prototype-profile-review.md#demo-iot-to-ui-source-trace-update-2026-11-12-refs-156-184-187-189-134) | #156 additive dated update at `main` `e4854bd7e`: #189 now has a source screen `#/simulator` with a local browser check (design Not supplied, budget alert not verified, no live acceptance); #187 is a partial control surface (start and stop in source, replay, speed and pause only as library code); employee Quality sensor panel design Not supplied; source cadence is five minutes against the owner one-minute target; five-home scope of Quality AI NOT verified by a bounded, nonexhaustive trace. Preserves the 2026-10-18 rows and the executable register (74 screen issues, 0 designs supplied, blocked); no approval, tick, source change or live run | 2026-11-12 Documentation, link and diff review only; `tools/check-design-trace.py` and the local gate were not run |
| [Zava Forward Prototype Profile Review: registered screen to journey, task flow and design artefact map](./research/ux/zava-forward-prototype-profile-review.md#registered-screen-to-journey-task-flow-and-design-artefact-map-2026-11-14-refs-156) | #156 additive dated map of sixteen registered screens and routes, each with a journey link and a task flow or named gap; thirteen link a written design record, the rest only the atlas trace or none. No versioned design is supplied, the 74-row register and Blocked gate are unchanged, and criterion 1 stays unticked | 2026-11-14 Documentation, link and diff review only; `tools/check-design-trace.py` run to confirm the register is unchanged |
| [Prototype Learnings and Simplicity Review](./research/ux/prototype-learnings-and-simplicity-review.md) | Historical simplicity/platform learning plus requested UX Designer draft review: exact-intent/tab-local recovery, owner/source reconciliation and unique #58 journeys absent from main. Corrects untested first-task claims; real AI/SQL/Azure, human UX and quality/value gates stay separate | 2026-10-13 |
| [Zava Forward Workbench Design System Foundations](./research/ux/design-system.md) | Owner-selected Fluent 2 adoption supersedes the extend proposal (#150). Partial sourced token/native foundations; circle/O, square/W, triangle/! markers, explicit cluster safety counts and selected-filter words. Seven-state inventory and actual AI draft-review controls; synthetic local browser checks, not full Fluent runtime delivery or human accessibility acceptance. Adds a journey, requirement, design artefact, web surface and automated test matrix (#149) where every human-evidence cell stays pending human test. Records the public welcome page's deck-derived palette as the one owner-directed exception to the teal palette (2026-11-20). Adds the labelled-field and check-row pattern, the decision, handover and sensor card classes, the journey strip alignment rule, one link colour (its exclusion list inside `:where()`) and a compact link height set by a zero-specificity `:where()` rule, tabular figures, the narrow-screen page-end space, the owner-requested removal of the focus frame on the main container (accessibility review pending) and the statement that the app palette is unchanged (2026-11-20) | 2026-11-20 |
| [Employee Case Workspace Redesign](./research/ux/employee-case-workspace-redesign.md) | Issue #526 specification and implementation boundary: six evidence-based journey steps, summary strip, tabs (nine at the 2026-10-28 boundary, ten from 2026-11-20) and consistent draft/proposal reviews. Constructed-data unit, browser/37-state axe, keyboard and actual 200% zoom checks pass after mobile spacing/focus corrections. No new journey/confidence API fields; chat answers retain their separate proposal-review route. Screen-reader, staff usability, live acceptance and publication gates remain separate. The 2026-11-20 update records ten tabs with Home sensors after Quality and handover, an equal-height journey strip (three columns from 900 to 1199px), the closed-case summary, the quality decision and handover cards and one scrolling tab row at 899px and below; engineering checks only; the costs the final review measured at 1024px and left open are recorded | 2026-11-20 |
| [Staff Workbench UX Review and Case Screen Change Set (2026-11-20)](./research/ux/staff-workbench-ux-review-2026-11-20.md) | Scope and evidence of two designer reviews of the staff workbench (49 URLs, three widths, synthetic data, snapshot `5e7af3e01`); the four owner-reported case screen defects with cause, fix and checks; 64 findings with dispositions (F1 to F24, F01 to F40); a second pass of two final reviews (49 and 24 criteria, four failed) and their 22 new defects with outcomes; decisions taken on the owner's behalf, including the owner-requested removal of the focus frame on the main container (accessibility review pending); open owner decisions CD1 to CD12 and D1 to D14; and the Entra account-not-linked case recorded as an identity setup fact, not a UX defect. Engineering checks only: no user research, screen-reader run, other-browser run or named-human wording review, and no conformance claim | 2026-11-20 |
| [Zava Forward Workbench WCAG 2.2 Conformance Baseline](./research/ux/wcag-conformance-baseline.md) | Proposed WCAG 2.2 AA target and scope, structured eight-dimension workbench audit (keyboard, focus order/visibility, name/role/value, status messages, contrast, reflow/zoom, target size, error identification), accessible-equivalents inventory for the Leaflet map, Overview SVG charts, `ProgressViews` `<meter>` charts, steppers and all 15 `.table-scroll` captioned/row-header tables (`test_accessibility_baseline.py`, `test_wcag_workbench_baseline_151.py`), conversational assistant keyboard, focus, Chromium CDP AXTree and polite live-region checks (#159, automated engineering evidence only), manual role check record, recorded gaps (including `/law.html`) and draft accessibility statement (issues #151, #119, #159). Error-identification inventory 9 and table inventory 15 on 2026-11-15; owner confirmation and all human assistive-technology, screen-reader, zoom and user acceptance runs (#155) remain open; no conformance claim. Adds the welcome page redesign status: what was kept and checked, and the screen-reader, keyboard, zoom and other-browser passes not run (2026-11-20). Adds the staff workbench UX update status: labelled fields, one shared invalid-field site, the scrolling tab row, link colour and target size, page titles, the owner-requested removal of the focus frame on the main container (accessibility review pending), the checks that ran and the passes not run (2026-11-20) | 2026-11-20 |
| [Production UX Acceptance Protocol (chat widget and case view)](./research/ux/production-ux-acceptance-protocol.md) | Criterion status, human test scripts (keyboard, NVDA/VoiceOver, 320 px, 200 percent text, 400 percent zoom, resident consent journey) and blank record tables for the production acceptance carried into #619. All rows Not run; no conformance claim. 2026-11-17 adds the local 320 px reflow and reduced-motion result and a person-run checklist | 2026-11-17 |
| [Equity, journey ownership and user research test plan](./research/ux/equity-journey-test-plan.md) | Plan and blank records for keyboard and screen reader checks, missing-data human review, journey owners and the draft aggregate-only user research protocol (#128). Nothing run or agreed; no usability or fairness claim. Second slice adds a paired-cohort priority check for the deterministic policy | 2026-11-04 |
| [Usability testing programme plan](./research/ux/usability-test-programme-plan.md) | Moderated test programme specification and deterministic `src/core` `usability_programme` contract/evaluator (#155): 5 to 8 participants across all 13 representative cohorts (plus 2 to 3 `proxy-pilot`), 21 live-derived scripts from `profile_journey_contract`, `journey_register` and `learning_test_bundles`, accessibility and separate consent gates, `SA-010` prior `named_human` staff agreement and sub-5 `None` cell masking, backlog-linked `UF-NNN` findings, and a labelled `Synthetic walkthrough - not user validation` (`not_user_validation = True`) baseline retaining `supported`, `not_supported` and `inconclusive` outcomes. All human sessions, staff `SA-010` agreement and DPO sign-off remain `Not run`; no human usability validation claimed | 2026-11-15 |
| [Regulatory Alert and Home Chat Acceptance Kit](./research/ux/regulatory-ux-acceptance-protocol.md) | Per-role keyboard and screen-reader scripts, frozen comprehension answer key and blank record tables for the two unmet #215 criteria. All rows Not run; no conformance or comprehension claim | 2026-11-03 |
| [Zava Forward Workbench Supported Devices Proposal](./research/ux/supported-devices-proposal.md) | Proposed desktop, laptop, tablet and reflow widths for owner ratification (issue 152, OQ-004/011). Not decided; browsers, assistive tools and field or mobile use remain open | 2026-11-01 |
| [Zava Forward Workbench Content Standard, Glossary and Copy Audit](./research/ux/content-standard.md) | Plain-language content standard, status and next-action glossary, blocked-message pattern (reason, owner, next action), AI suggestion wording (SA-003, SA-004) and the core-flow copy audit (issue #153). Named human review of resident-facing wording, reading-age targets and user testing remain open. Adds a proposed required and optional marking rule, the field-error split (one short sentence for validation, three parts for blocked or refused actions) and the new handover and Home sensors wording with its owners, still to be confirmed by the roster owner (2026-11-20) | 2026-11-20 |
| [Resident Chat Learning Record (synthetic demo)](./research/ux/resident-chat-learning-record.md) | What the synthetic resident demo chat saves per question, why, its 14-day and 2,000-row bounds, the operator summary of unrouted questions, and that real-resident use needs DPO and Legal approval (#163 deferred). Refs #466 | 2026-11-01 |
| [Resident Demo Web App UX Redesign Specification](./research/ux/resident-demo-redesign-2026-11-04.md) | UX specification for the #462 resident showcase addressing 2026-11-04 owner demo feedback: hidden form during sign-in loading with preserved email on error, icon-only `Account` button, top case summary (rules default, opt-in AI with source links and fallback), sticky section navigation, timeline/documents/funding hierarchy, and relocated temperature/humidity sensors with 24-hour synthetic forecast. Design specification only; no code modified, no user or screen-reader acceptance claimed. Refs #462. The 2026-11-04 live sensors walk (#1072) found the fail-closed no-readings message and records the blocked seed and the owner decision needed. | 2026-11-04 |
| [Resident Demo Threat Model (Issue #462)](./research/resident-demo-threat-model-2026-11-16.md) | Design-time threat assessment of the synthetic resident showcase: public fake-email login, shared demo credential, session handling, cross-case access, database fields and deployment isolation, with accepted risks. Not a penetration test, security acceptance, DPO approval or deployment authority. Refs #462. | 2026-11-16 |
| [Resident Demo Threat Model Update for Main 1c9ac230 (Issue #462)](./research/resident-demo-threat-model-update-2026-11-17.md) | Dated addendum after a non-rewriting integration of current main: derived sensor freshness keys, validation provenance (historical, original and newly witnessed) and what stays unproved. Not a security acceptance, penetration test, DPO approval or deployment authority. Refs #462. | 2026-11-17 |
| [Resident Synthetic Showcase Live Proof (Issue #462)](./research/resident-showcase-live-proof-2026-11-18.md) | Live desktop Playwright and Azure evidence for the deployed synthetic resident showcase: login and negative paths, cookie flags, case binding, resources, actual spend against the USD 700 cap, stop plan and a per-criterion proven/unproven table. Not a security or accessibility acceptance. Refs #462. | 2026-11-18 |
| [Resident Synthetic Showcase Live Recheck (Issue #462)](./research/resident-showcase-live-recheck-2026-11-18.md) | Second live desktop pass with retained JSON, cost and Azure files and screenshots; resolves the `phone` canary hit, corrects the override-identity comparison, restates criteria 1, 2, 6 and 7 as proven or unproven. Not a security or accessibility acceptance. Refs #462. | 2026-11-18 |
| [Resident Synthetic Showcase Live Check r3 (Issue #462)](./research/resident-showcase-live-r3-2026-11-18.md) | Third live desktop pass with retained JSON and two sign-in screenshots; exact rate-limit count, #455 rubric run history and unresolved review thread, arithmetic cost estimate, per-criterion table; criterion 2 stays unmet |
| [Resident Synthetic Showcase Live Check r4 (Issue #462)](./research/resident-showcase-live-r4-2026-11-19.md) | Fourth live desktop pass (36 checks), test proof for the PR 455 fixture-identifier thread and per-criterion table |
| [Resident Synthetic Showcase Live Check r5 (Issue #462)](./research/resident-showcase-live-r5-2026-11-22.md) | Fifth live desktop pass (36 checks), changed digest and minReplicas 1 noted, per-criterion table |
| [Resident Synthetic Showcase Live Check r6 (Issue #462)](./research/resident-showcase-live-r6-2026-11-23.md) | Sixth live desktop pass (36 checks) on API 0000054 and resident 0000026, per-criterion table; criterion 2 unproven |
| [Resident Showcase Criterion 2 Hosted Evidence r7 (Issue #462)](./research/resident-showcase-live-r7-2026-11-23.md) | Hosted PR #455 run history and bot-authored score commits prove criterion 2 without a push; per-criterion table |
| [Resident Showcase HSTS Header and Live Recheck r8 (Issue #462)](./research/resident-showcase-live-r8-2026-11-23.md) | 36 live checks on revision 0000027, missing HSTS header fixed in source with tests (not redeployed), per-criterion table |
| [Resident Showcase Server Header Disclosure and Live Recheck r9 (Issue #462)](./research/resident-showcase-live-r9-2026-11-23.md) | 36 live checks on revision 0000028, Python version removed from the Server header in source with a regression test (not redeployed), per-criterion table |
| [Resident Showcase Content-Length Guard and Live Recheck r10 (Issue #462)](./research/resident-showcase-live-r10-2026-11-23.md) | 36 live checks on revision 0000028, non-ASCII Content-Length no longer drops the connection (source and regression test, not redeployed), per-criterion table |
| [Roster Scope for Entra Staff Re-proof (Issue #2164)](./research/issue-2164-roster-scope-recheck-2026-11-22.md) | Fix 6a03928ccb confirmed on main, scope-bypass and view-only tests re-run, per-criterion table |
| [Staff identity.verified Audit (Issue #2164)](./research/issue-2164-staff-verified-audit-2026-11-23.md) | Audit of every identity.verified caller; sensor review draft gate now matches the bound roster row and refuses view-only; per-criterion table |
| [Deployed Code Proof (Issue #2164)](./research/issue-2164-deployed-code-proof-2026-11-23.md) | Read-only marker grep shows the demo API carries the assistants roster-scope fix; sensor draft fix not yet deployed; per-criterion table |
| [Deployed Code Proof, Revision 69 (Issue #2164)](./research/issue-2164-deployed-code-proof-2026-11-25.md) | Marker greps on revision 0000069, tests re-run, live restricted-row proof still unproven; per-criterion table |
| [Bound Tenant Binding (Issue #2164)](./research/issue-2164-bound-tenant-binding-2026-11-23.md) | Assistants and sensor draft gates apply the legacy-tenant rule to bound Entra staff rows; regression test added; live restricted-row proof unproven for the demo |
| [Resident Portal Documentation Integration Status (Issue #441)](./research/resident-portal-441-live-status-2026-11-18.md) | Live-demo assessment of the one unticked #441 criterion (FR-044/AC-084 owner disposition): evidence checked and why it stays unproven |
| [Resident Demo Authority End Live Check (Issue #521)](./research/resident-demo-authority-live-521-2026-11-18.md) | Source tests, live app expiry setting `2028-01-01T00:00:00Z` and a Playwright sign-in on the deployed synthetic showcase, with a per-criterion table. Live SQL window unproven (private server). Refs #521. | 2026-11-18 |
| [Resident Demo Authority End Live Check, Run 2 (Issue #521)](./research/resident-demo-authority-live-521-r2-2026-11-18.md) | Repeat with raw read-only `az` output retained, fresh Playwright sign-in and per-criterion table; SQL login refused (private-only), registry and activity log give no commit or apply time. Criterion 4 partly proven. Refs #521. | 2026-11-18 |
| [Resident Demo Authority End Live Check, Run 3 (Issue #521)](./research/resident-demo-authority-live-521-r3-2026-11-19.md) | Live expiry still `2028-01-01T00:00:00Z` on newer revision `0000014`; retained raw `az` output and sign-in with screenshots. Criterion 4 partly proven; SQL, image commit and apply time unproven. Refs #521. | 2026-11-19 |
| [Chat and Memory Data Protection Analysis Record](./research/chat-memory-dpia.md) | Draft only: [staff hardening boundary](./research/chat-memory-dpia.md#staff-chat-engineering-boundary-2026-10-27-refs-157162159164163) records canonical question warning, shared cited routes, default-deny dispatch, bounded context and content-free consumption receipts; [2026-11-15 runtime residency/handling contract](./research/chat-memory-dpia.md#enforced-model-provider-and-region-position-2026-11-15-refs-163) enforces `uksouth` `Standard` / EU data-zone allowlists, zero training, content-filtering vs 30-day abuse-monitoring disclosure, cross-border transfer gating and pre-approval retention blocking (`chat_provider_position.py`); and [whole-system processing, derivative-dispatch and persisted rights-ledger controls](./research/chat-memory-dpia.md#whole-system-processing-derivative-dispatch-and-rights-request-controls-2026-11-15-refs-121) enforce intact-attachment gating (`storage_approves_ai_dispatch=False`) and statutory rights tracking (`uk_hosting_does_not_prove_uk_inference_residency: True`, `provider_erasure_confirmed=False`). Vendor terms stay not DPO-accepted and decisions D1 to D8 stay Not recorded; no approved production retention, lawful basis, notice or DPIA (#121/#157/#162/#159/#164/#163) | 2026-11-15 |
| [Chat Storage Approval for the Synthetic-Data Demo](./research/chat-demo-storage-approval-2026-11-01.md) | Owner decision 2026-11-01 enabling chat storage for the synthetic-data demo only: DPIA, lawful basis, notice and 30-day retention references the deploy settings point to. Not a production or real-data approval; #163 criteria 2 and 5 stay deferred | 2026-11-01 |
| [Azure SQL Ledger Load, Restore and Deletion Evidence (Demo)](./research/sql-ledger-live-2026-11-18.md) | Live measured evidence for #114 on the synthetic demo: 30-minute five-session load against PRD limits, cost estimate, point-in-time restore with deletion re-application (DH-005), and the per-year ledger verification gap in the deployed image | 2026-11-18 |
| [Azure SQL Ledger Tamper Evidence and Per-Year Verification Rerun (Demo)](./research/sql-ledger-live-r2-2026-11-18.md) | Second live run for #114: tamper detection on live audit entries (edit, delete, reorder, truncate, digest), per-year sealing, native ledger check blocked by permission, per-criterion record | 2026-11-18 |
| [Azure SQL Ledger Re-verification (Demo, 2026-11-23)](./research/issue-114-live-reverify-2026-11-23.md) | Fresh read-only live probe for #114 (7,022 entries intact, gate absent from the orchestrator image), one added test, per-criterion record |
| [Issue 114 Live Re-verification (Demo)](./research/issue-114-live-reverify-2026-11-18.md) | Per-criterion re-check of #114: 62 local tests pass for per-year verification; deployed image lacks the reliance gate, so the live criterion stays unproven | 2026-11-18 |
| [Issue 115 Ledger Digest Live Verification (Demo)](./research/issue-115-ledger-digest-live-2026-11-22.md) | Tests, daily digest job, unlocked 365-day policy and enabled alerts checked on the demo; lock and mismatch drill unproven |
| [Issue 114 Live Re-verification (Demo), 2026-11-22](./research/issue-114-live-reverify-2026-11-22.md) | 62 ledger and recovery tests pass; deployed API revision 0000053 postdates the reliance-check merge; sealed-year, load and DH-005 live proofs stay unproven |
| [Issue 114 First Unmet Demo Criterion](./research/issue-114-first-unmet-demo-criterion-2026-11-19.md) | Per-criterion record for #114 on the synthetic demo: per-year audit and ledger digest verification proven by 62 repository tests but unproven on the deployed image; load and backup criteria not re-run | 2026-11-19 |
| [Issue 114 Live Re-run (Demo), 2026-11-19](./research/issue-114-live-r2-2026-11-19.md) | Fresh 62-test pass for per-year ledger verification and read-only deployed-image check; deployed image unchanged, so the live criterion stays unproven |
| [Issue 184 Child Stories Closed (Demo)](./research/issue-184-child-stories-demo-2026-11-19.md) | Per-criterion record for #184: all five sub-issues closed as completed on 2026-11-19; other criteria not re-run; no source change. |
| [Issue 114 Live Re-run (Demo), 2026-11-19](./research/issue-114-live-r2-2026-11-19.md) | Fresh 62-test pass for per-year ledger verification and read-only deployed-image check; deployed image unchanged, so the live criterion stays unproven |
| [Issue 184 Child Stories Closed (Demo)](./research/issue-184-child-stories-demo-2026-11-19.md) | Per-criterion record for #184: all five sub-issues closed as completed on 2026-11-19; other criteria not re-run; no source change. |
| [Issue 114 Live Re-run (Demo), 2026-11-19](./research/issue-114-live-r2-2026-11-19.md) | Fresh 62-test pass for per-year ledger verification and read-only deployed-image check; deployed image unchanged, so the live criterion stays unproven |
| [Issue 184 Child Stories Closed (Demo)](./research/issue-184-child-stories-demo-2026-11-19.md) | Per-criterion record for #184: all five sub-issues closed as completed on 2026-11-19; other criteria not re-run; no source change. |
| [Easy Auth Intermittent 500s Under Concurrency](./research/easy-auth-intermittent-500-2026-11-03.md) | Empty-body 500s on the cutover test demo API (issue 810): ingress `Http` was insufficient; sidecar logs and stub A/B isolate the API's HTTP/1.0 close-per-response as the cause, fixed in source, deployed (image 4d56cf609) and verified live (0 x 500 in about 1,300 further requests, including signed-in resident traffic; staff-token burst still open) | 2026-11-04 |
| [Deployed Demo Parity Proof, Live Run 2026-11-18](./research/deployed-parity-live-2026-11-18.md) | Per-criterion proven and unproven results for the unticked issue 350 criteria on the synthetic demo (Playwright and Azure CLI): browser API 302 still failing, models and OSM map configured, assistants release-gated, law store and photo deferred, time status 500 defect. |
| [Deployed Demo Parity Proof, Live Run 2 2026-11-18](./research/deployed-parity-live-r2-2026-11-18.md) | Re-measurement of the ten unticked issue 350 criteria with retained raw output: browser API 302 still failing, 16 assets served (8 older than head), ledger 1,722 entries, CSV own-queue 133 versus list 16, time status 500 reproduced, law store and photo deferred. |
| [Deployed Demo Parity Proof, Live Run 3 2026-11-18](./research/deployed-parity-live-r3-2026-11-18.md) | Third live re-measurement of the ten unticked issue 350 criteria: none fully proven; browser API 302, time status 500, law and photo 503 unchanged; new release-scope suspension, ledger 1,943, closed CSV 537 agrees. |
| [Issue 350 Deployed Parity, Live Run 4 2026-11-20](./research/issue-350-live-r4-2026-11-20.md) | Fourth live re-measurement: none fully proven; time status now 200 and gated, scheduled jobs exist; own-queue list 16 against CSV 133 traced to a stale SQL owner column and fixed locally in `SqlStore` (not deployed). |
| [Issue 120 Time Capture Ledger Defect 2026-11-19](./research/issue-120-live-time-capture-ledger-2026-11-19.md) | Live 500 on `/api/time/status` traced to an Azure SQL ledger-table ALTER; nullable-column fix and per-criterion table. |
| [Plain-language copy audit on the live demo (#153)](./research/plain-language-live-153-2026-11-18.md) | Playwright audit of status names, errors and AI labels on the synthetic demo against the content standard; five open findings and a per-criterion proven/unproven table. Named human wording review stays unproven. |
| [Content audit of deployed demo screens, second run (#153)](./research/content-audit-live-153-2026-11-18.md) | Playwright audit of 43 redacted staff and resident screens, case-page tabs included, findings N1 to N6 and per-criterion result; human-review criterion stays unproven |
| [Content re-check and per-criterion audit, third run (#153)](./research/content-recheck-153-live-2026-11-18.md) | Fresh live probes of Finance, case tab and API error bodies; R1 to R7 findings; named-reviewer criterion unproven, three ticked criteria partly proven |
| [Content re-check, fourth run (#153)](./research/content-recheck-153-live-r4-2026-11-18.md) | Repeat live probes on revision 0000032 match the third run; per-criterion table; named wording review still unproven |
| [Wording defect fix and per-criterion result (#153)](./research/wording-defects-fix-153-live-r5-2026-11-18.md) | Source fix for the Finance "Held"/"envelope" wording and the handoff "Unassigned" owner wording, local test evidence, per-criterion proven/unproven table |
| [Human-review effectiveness demo evidence (#223)](./research/human-review-live-223-2026-11-18.md) | Offline harness, targeted tests and a live review-record probe on the synthetic demo; per-criterion proven/unproven table. Real-reviewer competence, measured effort and OQ-017 authority stay unproven. |
| [Cut-over Gate Demo Proof, Live Run 2026-11-18](./research/cutover-gate-live-2026-11-18.md) | Per-criterion results for the three unticked issue 201 criteria: repointing and healthy revision proven, src build provenance unproven (private registry), mvp/data (archive v0.21.0) and sign-off owner-only, legacy-reference checker failing on three test files. |
| [Cut-over Gate Demo Proof, Second Live Run 2026-11-18](./research/cutover-gate-live-r2-2026-11-18.md) | Second per-criterion table for issue 201: in-container proof that the running image holds only the three src distributions; build-run record still absent; mvp/data and sign-off owner-only; legacy-reference violations grew to 45. |
| [Issue 195 Build Provenance, 2026-11-19](./research/issue-195-build-provenance-live-2026-11-19.md) | Per-criterion table for the three unticked epic criteria; commit provenance added to the api image and logs |
| [Post-Cleanup References and Live Health, Live Run 2026-11-18](./research/issue-203-live-references-evidence-2026-11-18.md) | Per-criterion results for the two unticked issue 203 criteria: legacy-reference checker reports 11 violations in three regression-test files (documents clean), deployed revision healthy and pull-request CI green, build provenance and main-branch CI unproven. |
| [Post-Cleanup References and Live Health, Second Live Run 2026-11-19](./research/issue-203-live-20261119T1527Z-2026-11-19.md) | Legacy-reference checker now passes (0 violations, 8 tests OK) so criterion 1 is proven against its allow-lists; criterion 5 stays unproven (no CI on the main head, no deploy run, registry unreadable). |
| [Legacy-Reference Checker Exemption and Live Health, Issue 203, 2026-11-18](./research/issue-203-checker-live-evidence-2026-11-18.md) | Checker now exits 0 through documented guard and dated-record exemptions; criterion 1 stays unproven (literal), criterion 5 partly proven (revision 0000032 healthy, PR CI green; no build provenance or main push CI). |
| [Post-Cleanup References and Live Health, Second Live Run 2026-11-18](./research/issue-203-refs-verify-live-2026-11-18.md) | Per-criterion results for the two unticked issue 203 criteria with retained raw output: 20 legacy-reference violations remain and need a full-tier checker change; deployed revision healthy and pull-request CI green; build provenance and main-branch CI unproven. |
| [Issue 203 README Archive-Tag Fix and Criterion Results, 2026-11-19](./research/issue-203-readme-tag-live-2026-11-19.md) | Last legacy-reference violation fixed (index row now names the archive tag); checker exits 0 and 8 tests pass; deployed-app and CI criterion stays unproven for lack of build provenance | 2026-11-19 |
| [Post-Cleanup References and Live Health, Fourth Live Run 2026-11-21](./research/issue-203-live-20261121-2026-11-21.md) | Criterion 1 proven again (checker 0 violations, 8 tests); criterion 5 partly proven (healthy revisions, `/healthz` 200, src-ci green on a post-cut-over main dispatch run); image provenance unproven because the api logs `commit=unknown` and the registry is private. No source change |
| [Post-Cleanup References and Live Health, Fifth Live Run 2026-11-22](./research/issue-203-live-20261122-2026-11-22.md) | Criterion 1 proven again at `origin/main` (checker 0 violations, 8 tests); criterion 5 partly proven (revisions 0000053 and 0000025 healthy, `/healthz` 200, src-ci green on a post-cut-over main dispatch run); image provenance still unproven (`commit=unknown`, no `src-deploy.yml` run). No source change |
| [Post-Cleanup References and Live Health, Sixth Live Run 2026-11-23](./research/issue-203-live-20261123-2026-11-23.md) | Criterion 1 regressed at `origin/main` (checker exit 1 on a new rubric guard test) and is proven again after allowlisting it; criterion 5 still partly proven (apps healthy, image provenance unproven) |
| [Post-Cleanup References and Live Health, Third Live Run 2026-11-19](./research/issue-203-live-recheck-2026-11-19.md) | Criterion 1 now proven (checker reports 0 violations at the main head); criterion 5 partly proven (apps and revisions healthy; digest provenance and main CI unproven). No source change |
| [Issue 203 Literal Legacy-Reference Search and Live Health, 2026-11-19](./research/issue-203-live-20261119-2026-11-19.md) | Classified literal search (2,469 lines; 58 live, all intentional) with checker at 0 violations; deployed app healthy; build provenance and push-triggered main CI still unproven | 2026-11-19 |
| [Issue 203 Criteria Refresh, 2026-11-19](./research/issue-203-refresh-live-2026-11-19.md) | Checker exits 0 and 8 tests pass at head 7ea3a1ff6; deployed apps answer 200; build provenance to src/ still unproven and needs the FULL tier |
| [Issue 203 Literal Legacy-Reference Search and Live Health, 2026-11-19](./research/issue-203-live-20261119-2026-11-19.md) | Classified literal search (2,469 lines; 58 live, all intentional) with checker at 0 violations; deployed app healthy; build provenance and push-triggered main CI still unproven | 2026-11-19 |
| [Issue 203 Criteria Refresh, 2026-11-19](./research/issue-203-refresh-live-2026-11-19.md) | Checker exits 0 and 8 tests pass at head 7ea3a1ff6; deployed apps answer 200; build provenance to src/ still unproven and needs the FULL tier |
| [Post-Cleanup References and Live Health, Third Live Run 2026-11-19](./research/issue-203-live-recheck-2026-11-19.md) | Criterion 1 now proven (checker reports 0 violations at the main head); criterion 5 partly proven (apps and revisions healthy; digest provenance and main CI unproven). No source change |
| [Entra Browser Sign-in Proof on the Deployed Demo](./research/entra-signin-live-demo-2026-11-18.md) | Issue 349: live Playwright proof of Entra sign-in, anonymous 401, role-scoped `/api/me`, logout and denial paths on the demo apps, per-criterion status and what a real-user tenant registration still needs |
| [Repoint to src Audit and Live Image Evidence](./research/src-repoint-live-audit-200-2026-11-18.md) | Issue 200: per-criterion audit of CI, Docker and live revision on the demo; local image contract passes, fresh tag push not performed |
| [Issue 200 Live Audit, Container Criterion](./research/issue-200-live-20261118T1618Z-2026-11-18.md) | Second audit of issue 200: live exec proof of non-root, no-data containers on the demo API and resident app, 52-revision history with historical tags; criterion 3 parts a to c proven, fresh tag deployment not performed |
| [Issue 200 Live Audit 3, Container Criterion](./research/issue-200-live-20261119T0848Z-2026-11-19.md) | Third audit of issue 200 with fresh live probes of revision 33: non-root, no-data proven; historical tags kept; a new tag proven only by revision history because the private registry window was not taken |
| [Issue 1844 Live Criteria Audit](./research/issue-1844-live-20261119-2026-11-19.md) | Per-criterion audit of the mobile map summary issue against the desktop-only demo decision; none unmet, no source change |
| [Issue 1844 Live Re-proof, Mobile Map Summary](./research/issue-1844-live-20261122-2026-11-22.md) | Failing-first and passing browser evidence on main for all eight narrow-viewport states; per-criterion table, no source change |
| [Issue 1844 Live Close-out, Mobile Map Summary](./research/issue-1844-live-20261123-2026-11-23.md) | Re-proof on main and live API revision 0000054: failing-first and 436-pass browser run, live served-byte identity and narrow-viewport probe; per-criterion table, no source change |
| [Issue 1844 Live r2, Remaining Criterion](./research/issue-1844-live-r2-2026-11-23.md) | Confirms only the owner-gated criterion 6 remains for the mobile map summary issue; no source change |
| [Issue 1844 Live r3, Re-verification on API 0000055](./research/issue-1844-live-r3-2026-11-23.md) | Reruns the map browser check on the head and the live probe on revision 0000055; criteria 1 to 5 proven on the harness, criterion 6 owner-gated; no source change |
| [Issue 1844 Live r9, Browser-free Pin and Re-verification on API 0000072](./research/issue-1844-live-r9-2026-11-25.md) | Adds a browser-free test pinning the narrow-width map summary rule; reruns the harness (436 pass) and the live probe on revision 0000072 |
| [Issue 202 Live Audit, Archive Tag and Legacy Deletion](./research/issue-202-live-20261118T1643Z-2026-11-18.md) | Audit of issue 202: registry-first ordering proven (#302 before #499), `v0.21.0` published, no tracked legacy files; the two `mvp-*` workflow files remain dispatch-only and disabled and the active ruleset requires no checks, so the workflow criterion is not fully proven; no source change |
| [Issue 202 Live Re-audit, Archive Tag and Legacy Deletion](./research/issue-202-live-20261119T1540Z-2026-11-19.md) | Refresh of the issue 202 audit: five criteria proven, workflow-removal criterion unproven (files disabled and dispatch-only, `mainprotect` requires no checks, 43 references need a full-tier change); no source change |
| [Issue 202 Live Refresh](./research/issue-202-live-20261119T154854Z-2026-11-19.md) | 2026-11-19 refresh: per-criterion table; the `mvp-ci` and `mvp-validation` removal is not done and needs the full tier (13 files, pinned hashes); no required checks exist; no source change |
| [Issue 470 Live Audit, Faster Local Gate](./research/issue-470-live-20261118T1639Z-2026-11-18.md) | Per-criterion audit of issue 470: 109 gate tests pass proving criteria 1, 2, 3 and 5; criterion 4 (measured full-run before/after) unproven because the full gate was not run |
| [Issue 144 Live Check, Container Hosting (2026-11-19)](./research/issue-144-live-20261119T154644Z-2026-11-19.md) | Live demo revision 0000033 lacks the Bicep hardening env and mounts; image and hardening criteria unproven, no source change |
| [Issue 470 Live Re-check, Faster Local Gate (2026-11-19)](./research/issue-470-live-2026-11-19.md) | 113 gate tests pass proving criteria 1, 2, 3 and 5; criterion 4 (measured full-run before/after) unproven, full gate not run |
| [Issue 470 Closure Evidence, Faster Local Gate (2026-11-22)](./research/issue-470-live-2026-11-22.md) | 123 gate tests pass proving criteria 1, 2, 3 and 5; criterion 4 (measured full-run before/after) unproven, speed-up PR 2272 unmerged |
| [Issue 470 Live Re-check r2, Faster Local Gate (2026-11-22)](./research/issue-470-live-r2-2026-11-22.md) | 128 gate tests pass proving criteria 1, 2, 3 and 5; criterion 4 (measured full-run before/after) unproven; PR 2272 now merged, full gate not run |
| [Issue 470 Live Re-check r3, Faster Local Gate (2026-11-23)](./research/issue-470-live-r3-2026-11-23.md) | 129 gate tests pass proving criteria 1, 2, 3 and 5; criterion 4 (measured full-run before/after in a PR) unproven and owner-gated; no source change |
| [Issue 470 Live Re-check r4, Faster Local Gate (2026-11-23)](./research/issue-470-live-r4-2026-11-23.md) | 129 gate tests pass proving criteria 1, 2, 3 and 5; `rpi-gate-timing.py compare --markdown` added for PR-ready tables; criterion 4 (measured full-run before/after) unproven, full gate not run |
| [Issue 470 Live r9, Before and After Full-Gate Timings (2026-11-24)](./research/issue-470-live-r9-2026-11-24.md) | Records serial 23 to 26 min (2026-10-27) versus retained receipts 2926.9 s (jobs 1), 2788 to 5297 s (jobs 2) and 2402.3 s (jobs 4); not like for like, controlled pair and PR entry unproven |
| [Issue 470 Live r10, Per-Group Wall Times From Two Retained Receipts (2026-11-27)](./research/issue-470-live-r10-2026-11-27.md) | Per-group wall times and critical chain of a failed (timeout, 4333.5 s) and a passed (jobs 2, 3114.1 s) full-gate receipt; pair not like for like, criterion 4 stays unticked |
| [Issue 1830 Live Audit, Gate Preflight and Timing](./research/issue-1830-live-20261118T1648Z-2026-11-18.md) | Per-criterion audit of issue 1830 with timing reports from seven retained full receipts; criteria 1 and 3 partly evidenced, 2 and 4 unproven (the preflight candidate refuses all selected execution); no source change |
| [Issue 1830 Live r3, No Buildable Criterion](./research/issue-1830-live-r3-2026-11-19.md) | Re-verification of the gate preflight and timing tools; every remaining criterion needs an owner decision, a pull request or lost data; no source change |
| [Issue 1830 Live r4, No Buildable Criterion](./research/issue-1830-live-r4-2026-11-19.md) | Re-verified 2026-11-19: preflight still refuses execution by design, no retained receipts; per-criterion table, no source change |
| [Issue 1830 Live r4, Blockers Unchanged](./research/issue-1830-live-r4-2026-11-19.md) | Fourth re-verification of the gate preflight and timing tools; no owner decision yet, so no criterion is buildable |
| [Issue 1830 Live r4, No Buildable Criterion](./research/issue-1830-live-r4-2026-11-19.md) | Fourth re-check; retained receipts are gone and preflight execution stays refused; no source change |
| [Issue 1830 Live r5, Preflight Executed (#1830)](./research/issue-1830-live-r5-2026-11-21.md) | Fifth re-check at head 0c497160e: executed preflight selectors, 320px and map browser reruns, negative control; no source change |
| [Issue 1830 Live r6, Preflight Rerun (#1830)](./research/issue-1830-live-r6-2026-11-22.md) | Sixth re-check at head 8bc751023f: preflight reruns, 320px negative control, map check, timing from four new full receipts; no source change |
| [Issue 1830 Live r7, Original #1297 Defect Replay (#1830)](./research/issue-1830-live-r7-2026-11-22.md) | Replay of the original #1297 320px defect at its parent commit, preflight tests and selectors, map check |
| [Issue 1830 Live r8, Close-out at 342fad401d (#1830)](./research/issue-1830-live-r8-2026-11-23.md) | No tooling drift since r7; preflight selectors, 56 unit tests and direct map and 320px browser checks re-run; criteria 1, 3 partly and 4 owner-gated, 2 proven for the demo |
| [Issue 1830 Live r9, Explicit Queue-Wait Reporting (#1830)](./research/issue-1830-live-r9-2026-11-23.md) | Timing report marks an unmeasured queue wait as null and refuses malformed or reversed lock lines; 59 tests OK; criteria 1, 3 partly, 4 owner-gated |
| [Issue 1830 Live r10, Malformed Receipt Refusal (#1830)](./research/issue-1830-live-r10-2026-11-23.md) | Timing report refuses non-JSON, incomplete, naive-time and reversed-time receipt commands with exit 2; 22 tests OK; criteria 1, 3 partly, 4 owner-gated |
| [Issue 1830 Live r11, Map Check Race (#1830)](./research/issue-1830-live-r11-2026-11-24.md) | Direct #1828 map check failed 5 of 5 at head on a sensor loading race; waits added, 3 of 4 reruns pass under load; one unrelated 390x568 flake |
| [Issue 1830 Live r12, Map Check Sub-pixel Flake (#1830)](./research/issue-1830-live-r12-2026-11-24.md) | The 390x568 focus-fit flake was a 0.17 px overshoot; 1 px tolerance passes 6 of 6 reruns at load 9 to 12 |
| [Issue 1830 Live r13, Owned-Server Health Window (#1830)](./research/issue-1830-live-r13-2026-11-24.md) | Preflight and map check re-proved; the fixed 10 s server health wait became a 60 s deadline, not measured before and after |
| [Issue 1830 Live r14, Map Check Settle Before Scan (#1830)](./research/issue-1830-live-r14-2026-11-25.md) | Preflight re-proved; the direct map check was intermittently red and a settle wait before the expanded scan took failures from 5 of 30 to 0 of 18 parallel runs |
| [Issue 1830 Live r15, Filter-Tile Focus Fit Stability (#1830)](./research/issue-1830-live-r15-2026-11-27.md) | Preflight re-proved; the direct map check's intermittent filter-tile geometry failure (2 of 14) now waits for a stable layout, 0 of 12 after |
| [Issue 1830 Live r16, Preflight Rejects Ignored Gate Options (#1830)](./research/issue-1830-live-r16-2026-11-27.md) | `rpi-checks.py --preflight` silently ignored `--extra-test` and other gate options; now refused, with a test |
| [Issue 1830 Live r17, Timing Analyzer Refuses Incomplete Receipts (#1830)](./research/issue-1830-live-r17-2026-11-27.md) | `rpi-gate-timing.py report` raised KeyError on hash-valid receipts missing `jobs`, `image_cache` or `sealed`; now refused, with a test |
| [Issue 1830 Live r18, Critical-Chain Hang (#1830)](./research/issue-1830-live-r18-2026-11-27.md) | `rpi-gate-timing.py report` never ended on coincident zero-length commands; fixed with a test; retained-receipt census |
| [Issue 2188 Live, Gate Speed-up Criteria](./research/issue-2188-live-gate-speed-2026-11-21.md) | Per-criterion evidence: layer cache 80.7 s to 1.3 s on one image, retry not implemented, tamper rejection tests pass |
| [Issue 2188 Live, Gate Speed-up Criteria Refresh](./research/issue-2188-live-gate-speed-2026-11-22.md) | Supersedes the retry finding: shard retry and receipt retries implemented, image build 70.5 s to 7.2 s, images still serial, gate-level pair unproven |
| [Issue 2187 Live, Gate Heavy Lock Scope](./research/issue-2187-live-gate-lock-2026-11-23.md) | Heavy lock only for browser, SQL and image groups already merged in #2215; #2286 did not touch it; no remainder; per-criterion table |
| [Issue 2188 Live, Concurrent Image Builds](./research/issue-2188-live-image-concurrency-2026-11-23.md) | Image groups now build up to four at a time, mssql stays exclusive, Trivy serialised; per-criterion table |
| [Issue 2188 Live, Wall Time in the Gate Receipt](./research/issue-2188-live-wall-time-2026-11-23.md) | Receipt records `wall_seconds`; before and after gate pair remains unproven; per-criterion table |
| [Issue 2188 Live, Retries in the Gate Timing Report](./research/issue-2188-live-timing-retries-2026-11-23.md) | Timing report and compare show receipt retries; per-criterion table |
| [Issue 2188 Live, Forged Retry Records Rejected](./research/issue-2188-live-retry-verify-2026-11-27.md) | Receipt verify now rejects a retry row with no log hash; per-criterion table |
| [Issue 2186 Live, Full Receipt Across Docs-only Moves](./research/issue-2186-live-full-receipt-docs-move-2026-11-21.md) | Full receipts now relax over inert main moves; code, tool and image moves still invalidate; end-to-end full receipt unproven |
| [Issue 1830 Live Criterion 1 Measurement](./research/issue-1830-live-20261119T1346Z-2026-11-19.md) | Timing from eight retained passed full receipts, queue wait from four gate logs, critical chain, parallel-versus-summed time and setup cost; `report --log` refusal fix; criteria 1, 3 and 4 partly proven, 2 unproven (Refs #1830) |
| [Issue 349 Tenant Prerequisites, Live Demo Re-verification](./research/issue-349-tenant-prerequisites-live-2026-11-18.md) | Issue 349: per-criterion proven/unproven status from read-only Azure checks (auth config, vault path, private endpoint) and Playwright runs with the test sign-in |
| [Issue 349 Tenant Prerequisites, Live Demo Round 3](./research/issue-349-tenant-prerequisites-live-r3-2026-11-18.md) | Issue 349: third live check adding the Entra authorize redirect URI, fresh curl and browser results and read-only vault and Easy Auth facts; per-criterion status |
| [Issue 349 Tenant Prerequisites, Live Demo Round 4](./research/issue-349-tenant-prerequisites-live-r4-2026-11-19.md) | Issue 349: fourth live check reproducing round 3 with fresh Playwright and Azure read-only evidence; criteria 1 and 3 partly proven, 4 not applicable |
| [Issue 349 Tenant Prerequisites, Live Demo Round 5](./research/issue-349-tenant-prerequisites-live-r5-2026-11-19.md) | Issue 349: fifth live check reproducing round 4; resident wrong-role probe failed at sign-in; criteria 1, 3 partly proven, 4 not applicable |
| [Issue 349 Tenant Prerequisites, Live Demo Round 6](./research/issue-349-tenant-prerequisites-live-r6-2026-11-19.md) | Issue 349: round 5 resident probe failure traced to worker-host DNS (sts.microsoftonline.com), not the application; no source change |
| [Issue 349 Tenant Prerequisites, Live Demo Round 7](./research/issue-349-tenant-prerequisites-live-r7-2026-11-21.md) | Issue 349: corrects the round 6 DNS diagnosis (resident account is federated to an unresolvable host), adds an Entra unassigned-principal denial; no source change |
| [Issue 349 Tenant Prerequisites, Live Demo Round 8](./research/issue-349-tenant-prerequisites-live-r8-2026-11-22.md) | Issue 349: Graph is now readable, so the single-tenant registration, 13 roles, credential and callbacks are proven directly; roster and wrong-role denial stay open; no source change |
| [Issue 349 Tenant Prerequisites, Live Demo Round 9 Close-out](./research/issue-349-tenant-prerequisites-live-r9-2026-11-23.md) | Issue 349 close-out against API 0000054 and resident 0000026: per-criterion verdict; criteria 4 and 5 stay open; no source change |
| [Issue 2204 Role Sign-in and Wrong-role Denial, Live Demo](./research/issue-2204-role-signin-wrong-role-denial-live-2026-11-21.md) | Issue 2204: live Programme Manager sign-in, permitted views and wrong-role denials on the demo, a local per-role and administrator matrix, and a per-criterion proven and unproven table |
| [Issue 2204 All Roles Live, One at a Time](./research/issue-2204-all-roles-live-2026-11-22.md) | Issue 2204: each of 13 ZavaForward app roles assigned through Graph one at a time, live sign-in, permitted views, wrong-role denials, assignment restored, per-criterion table |
| [Issue 2204 Contractor Binding and Capability Roles Live](./research/issue-2204-contractor-capability-combos-live-2026-11-22.md) | Issue 2204: Contractor with a roster binding (Azure SQL read, live sign-in) and each capability role stacked on the Programme Manager, assignment restored, per-criterion table |
| [Issue 2204 Law Store Enabled and Rule Actions Live](./research/issue-2204-rule-actions-law-store-live-2026-11-22.md) | Issue 2204: why the law store returned 503, enabling it with az, RuleAuthor action proven live, RuleOwner reaches the domain gates; distinct-owner approval unproven |
| [Issue 2204 Rule Owner Actions Live With a Second Identity](./research/issue-2204-rule-actions-owner-live-2026-11-22.md) | Issue 2204: Alan Steiner as RuleOwner ran approve, activate, hold, release and retire live; a RuleOwner-only identity cannot sign in (no staff role), MFA was not the blocker; per-criterion table |
| [Issue 2237 Retention 500, Live Demo](./research/issue-2237-retention-500-live-2026-11-22.md) | Issue 2237: live re-proof of GET /api/retention (200 in 55 of 55 calls), why the one-off 500 cannot be traced (replica gone, log queries refused), and a per-criterion table |
| [Issue 2135 Owner-Gated Criterion](./research/issue-2135-live-owner-gated-2026-11-23.md) | Issue 2135: the one remaining criterion (atlas owner confirms the bundle to opportunity mapping) is owner-gated and unproven for the demo, with the owner action to close it |
| [Issue 2237 Cause and Fix](./research/issue-2237-live-cause-and-fix-2026-11-23.md) | Issue 2237: the retention 500 traced to the 15 s SQL write-lock timeout from Log Analytics, the 503 mapping that fixes it, and a per-criterion table with the live re-proof on revision 0000054 |
| [Issue 2237 Smoke of API 0000055 and Resident 0000027](./research/issue-2237-smoke-0055-live-2026-11-23.md) | Live desktop smoke on 2026-11-23: retention 200, chat thread, employee map with sensor overlay, resident chart and start-up health, pass or fail per check for issues 2237, 2257 and 2244; nothing ticked |
| [Issue 223 Review Effort Measurement, Run 8](./research/issue-223-live-r8-2026-11-23.md) | Issue 223: measured review time retained in AI review evidence, test results, and a per-criterion table; nothing ticked |
| [Issue 223 Review Effort Aggregation, Run 9](./research/issue-223-live-r9-2026-11-23.md) | Issue 223: live report aggregates measured review time per task, test results, and a per-criterion table; nothing ticked |
| [Issue 223 Review Effort Totals, Run 9](./research/issue-223-live-r9-2026-11-23.md) | Issue 223: the AI live report totals measured review seconds per task, test results and a per-criterion table; nothing ticked |
| [Issue 2237 Live Re-proof on 0000055](./research/issue-2237-live-reproof-2026-11-23.md) | Issue 2237: live revision 0000055 contains the 503 write-lock mapping (container grep), the mapping fired 14 times in Log Analytics, no retention 500 since 2026-11-22, retention 200 in 56 of 56 calls, and a per-criterion table |
| [Issue 2237 Live Re-proof on 0000061](./research/issue-2237-live-reproof-2026-11-24.md) | Issue 2237: retention 200 in 55 of 55 calls on revision 0000061, the lock timeout answering 503 (30 times, no 500) on 0000058 to 0000060, and a per-criterion table |
| [Issue 2237 Live Re-proof on 0000067](./research/issue-2237-live-reproof-2026-11-24b.md) | Issue 2237: retention 200 in 56 of 56 calls on revision 0000067, only 503 lock timeouts (no 500) in 36 h of console logs, and a per-criterion table |
| [Issue 2237 Live Re-proof on 0000068 (2026-11-25)](./research/issue-2237-live-reproof-2026-11-25.md) | Issue 2237: retention 200 as Programme Manager on revision 0000068 (35 of 35 sequential and parallel calls), the 503 lock mapping firing live, no retention 500 in 48 h of console logs, and a per-criterion table |
| [Issue 2237 Retention Listing Tolerates a Busy Write Lock (2026-11-25)](./research/issue-2237-retention-unrecorded-listing-2026-11-25.md) | Issue 2237: why /api/retention still answered 503 under lock contention, the failing-first test and fix that return the list unrecorded, and a per-criterion table |




### Regulatory Sources

The [Regulatory Source Register](./regulatory/README.md) holds the authority
hierarchy, current-use status, change likelihood, monitoring cadence and
official links for every snapshot. Check it before relying on any file below.

| Topic folder | Snapshots | Use status summary |
| --- | --- | --- |
| [energy-efficiency/](./regulatory/energy-efficiency/) | Net Zero 2050 Target Order 2019; social rented sector MEES consultation and impact assessment 2025; government response and final impact assessment 2026 | 2026 government response and final impact assessment are the final policy position, not a commenced landlord duty; 2025 material is historical |
| [social-housing-regulation/](./regulatory/social-housing-regulation/) | Social Housing (Regulation) Act 2023; Safety and Quality Standard 2024; Awaab's Law regulations 2025 and Phase 1 and Phase 2 guidance | Phase 1 in force from 27 October 2025; Phase 2 planned from 30 November 2026 |
| [data-protection/](./regulatory/data-protection/) | UK GDPR current consolidated text; UK GDPR adopted text; Data Protection Act 2018 | Use the current consolidated UK GDPR text; the adopted text is historical |
| [retrofit-standards-and-funding/](./regulatory/retrofit-standards-and-funding/) | PAS 2035:2023 BSI overview; Warm Homes: Social Housing Fund Wave 3 technical annex | Overview and allocation method only; the licensed standard and grant agreement govern |

### Resources

| Document | Summary | Updated |
| --- | --- | --- |
| [Public comparator evidence](./resources/microsoft-industry-hub.md) | Public Microsoft customer stories for housing and nonprofits, retrieved 4 December, with applicability limits; replaces internal preparation material | 2026-12-04 |
| [AI Tokenomics](./resources/ai-tokenomics.md) | Public Tokenomics framing, dated model/metering observations and accepted-outcome gaps. Includes [27 November full Azure planning and protected AI pools](./resources/ai-tokenomics.md#full-azure-planning-and-protected-ai-pools-2026-11-27): persistent charges, explicit platform assumptions/allowances, nano/global versus mini/regional prices, proposed isolated class budgets and source-versus-live limits. The 18 November synthetic batch supersedes the dated 17 November "not run" state; actual billing, accepted-outcome cost and operational acceptance remain unproved. Internal-source and meeting provenance removed on 4 December | 2026-12-04 |

### Method and Memory

| Document | Summary |
| --- | --- |
| [Project Memory](./memory.md) | AMA programme process, capstone rubric review requirement, customer-first presentation and demo guidance, and owner preferences |
| [Capstone Assessment Guide](./method/ama-capstone-assessment-guide.md) | Complete FY27 participant rubric for technical excellence, communication and executive presence, consultative and stakeholder skills, and the thought leadership artifact |
| [Scientific Paper Writing and Review](./method/scientific-paper-writing-and-review.md) | Genre-sensitive writing techniques, evidence and venue-policy qualifications, and a dated four-source register |
| [Loop Goal Designer Prompt](./method/loop-goal-designer-prompt.md) | Coaching prompt that turns a recurring task into a Goal Card for an agent working in an assess, act, check and adjust loop |
| [Operator Suspension Drill Protocol](./method/operator-suspension-drill-protocol.md) | Witnessed suspension and manual fallback drill steps and blank record; no drill run or authority appointed (Refs #221) |
| [RPI Gate Preflight and Timing Method](./method/rpi-gate-preflight.md) | Non-receipt change-specific preflight (refuses all selected execution, exit 5), read-only full-gate timing analysis and benchmark protocol; partial delivery of issue #1830 (Refs #1830) |
| [Knowledge Base Log](./log.md) | Chronological record of knowledge base changes |

### Agents

| Agents | Purpose |
| --- | --- |
| `company-*` in [.github/agents/](../../.github/agents/) | Zava North Homes role agents for interrogating the problem. Grounded in [Company Profile Research](./research/company/company-profile-research.md) |
| [company-executive-reviewer.agent.md](../../.github/agents/company-executive-reviewer.agent.md) | Owner-delegated, draft-only target ratification or changes-requested decision; not company approval or operational authority |
| `ama-*` in [.github/agents/](../../.github/agents/) | AMA helper agents for solution orchestration, presentation communications and backlog delivery coordination |
| [AMA Scientific Paper Writer and Reviewer](../../.github/agents/ama-scientific-paper-writer-reviewer.agent.md) | Scoped write, revise and read-only assisted review modes with explicit evidence limits and human intellectual ownership |

## Maintenance

### Ingest a New Source

1. Classify the source using the categories in the repository instructions.
2. Place an official regulatory, funding or standards snapshot in the matching
   [regulatory/](./regulatory/) topic folder and add it to the
   [Regulatory Source Register](./regulatory/README.md). Record other sources
   in the synthesis that uses them.
3. Integrate the findings into the existing synthesis or project document.
   Create a new synthesis page only when no existing page can hold the topic.
4. Flag contradictions with existing pages rather than overwriting them.
5. Update this index and append an `ingest` entry to the
   [Knowledge Base Log](./log.md).

### File Back a Durable Answer

When a question produces a comparison, analysis or finding worth keeping,
save it into the relevant synthesis or project document with its evidence,
update this index when a page is added, and log it as a `query` entry.

### Lint the Knowledge Base

Run a lint pass before a major deliverable, submission or regulatory
commencement date. Check for:

* Broken relative links and files missing from this index. Run
  `python3 tools/check-legacy-references.py` to check changed Markdown links and
  that retired `mvp/` and `prototype/` paths name archive `v0.21.0` (Refs #203)
* Contradictions between syntheses, project documents and sources
* Stale claims superseded by a newer source or a regulatory change
* Snapshots past their monitoring cadence in the register
* Orphan pages with no inbound link from this index or another page

Record the result as a `lint` entry in the log.

### Placement Rules

| Material | Location |
| --- | --- |
| Official legislation, standards, policy, guidance or funding material | `regulatory/{topic}/` |
| Sector research and benchmarks | `research/sector/` |
| Research about Zava North Homes and its roles | `research/company/` |
| AMA training material and reusable prompts | `method/` |
| Internal or external resource pointers and their retrieved findings | `resources/` |
| Owner notes and preferences | `memory.md`, only when the owner asks |
| Problem specification, BRDs, ideas and presentations | Existing folders under `docs/` |
| Private owner material, such as the cohort map | `tools/cohort.md`, outside the knowledge base |

## Prospective Progress Capture Routing (2026-10-17, #102)

This is the current continuation of the earlier merged-#390 route above.
Start with the [core event/writer contract](../../src/core/README.md#historical-progress-evidence-and-declared-forecasts-102),
then the [prospective programme evidence boundary](./research/ux/customer-journeys/programme.md#prospective-progress-capture-continuation-2026-10-17-102)
and [unchanged report/export API](../../src/api/README.md#historical-progress-report-and-export-102).
Existing controlled stage, handoff and per-measure quality writers now append
precise versioned events. Actual-domain JSON/SQLite/task-owned local SQL Server
evidence covers rollback, failed recovery and post-COMMIT exact-once behavior.
Past gaps, legacy precision, nonexistent general forward/closure writers and
whole-home accepted-handover actuals remain unknown. Forecast/export criteria
and the original adverse #390 Review are unchanged. quality.py overlap with
parallel #88 is declared; independent final-head acceptance remains separate.
The single original Review completed with two Medium findings. Correction ONE
retains that adverse verdict, fails closed on later contradictory handoff
states, and explicitly proves event/audit counts after SQL committed refresh
failure/retry/restart. Final-head coordinator judgment is not self-awarded.
Authorized integration of merged sensor #393 onto main943febc2 retains its
closed exports/current-generator admission and prospective event recovery.
Combined301 checks ran:274 pass,27 explicit skips; original Review/correction
ONE unchanged. Independent PR #394 final-head gate remains outstanding.
Correction TWO addresses the independent Medium failure-audit regression:
truthful sanitized operational failure/rejection after rollback, original-error
and prior-prefix retention, no false success or committed rejection.
Original adverse Review/critique/correction ONE remain unchanged; final gate
still separate from engineering evidence.
Final correction TWO integrates resident #392 on mainbcb4871b, retaining both
SQL recovery scopes and sensor boundaries. Full core942 run/847 pass/95 skips,
actual integrated MSSQL35 pass and combined/image/static checks provide
engineering evidence; PR #394 independent exact-head gate remains outstanding.

The 2026-11-08 ranking publication current-main stabilization checkpoint for #440
(Refs #79 #1231) is appended to the
[cut-over evidence pack](../architecture/cutover-evidence-pack.md#ranking-publication-current-main-stabilization-checkpoint-2026-11-08-refs-440-79-1231).
It pins merged main source `a80acada` with the BRD, PRD and ADR identities,
records installed-package ranking publication, API boundary and cohort
selectors (core 76, API 53, agents 20, no skips) as local observations, and
keeps the pre-merge full receipt at `ac0f29f9` historical and source-qualified.
Recommendation is continue; #1258 and #1259 stay open owners. Whole #79, #1231
and #440 closure, policy sign-off, retention, deployed scheduling, live model
and Azure behaviour remain unproven.

The 2026-11-08 AI and employee chat current-main stabilization checkpoint for #440
(Refs #157 #159 #104 #107) is appended to the
[cut-over evidence pack](../architecture/cutover-evidence-pack.md#ai-and-employee-chat-current-main-stabilization-checkpoint-2026-11-08-refs-440-157-159-104-107).
It pins main `608c98e6` after #1275, #1271 and #1273, records the #157 and #159
status-drift correction without any new adoption, maps where AI is invoked for the
five assistants and employee chat, and records focused SQLite and fixture selectors
(SQL Server and Chromium skipped) with historical SQL and browser evidence kept
source-qualified. Recommendation is continue; real-provider behaviour, human and
named approvals, tokenomics and whole-epic closure remain unproven.

Correction 1 to that checkpoint (2026-11-08, after independent assessment) is the
[Correction 1 and currency](../architecture/cutover-evidence-pack.md#correction-1-and-currency-observed-2026-11-08t1155z-after-independent-assessment-review-440-c96a)
subsection. It records current main, #1278 on main, #1243 on its parent branch and
PR 1240 still open, scopes the earlier exclusions to the 608c pin, separates the
historical AWF 504 (recovered by the rootless installer in #1275) from the
unimplemented #1274 resilience, qualifies the assistant review wording and marks the
unused chat clean-up as pending triage, not deferred.

The [visible-demo integration checkpoint](../architecture/cutover-evidence-pack.md#visible-demo-integration-checkpoint-2026-11-08-refs-440-149-229-891)
(2026-11-08, base `6354b13f`) records PR 1286 and PR 1290 on main, the source
movement since the previous pin, where AI is invoked and the proposal-only ceiling,
and one historical generic employee model answer on the deployed demo as Azure
observed for that source only. Five-agent, case-grounded, sensor-grounded,
current-main deployment, cost, privacy and approval acceptance remain unproven, and
unmerged #184 and #1288 work is excluded. The recommendation is bounded continue.

The [demo stabilization current-main checkpoint](../architecture/cutover-evidence-pack.md#demo-stabilization-current-main-checkpoint-2026-11-09-refs-440-123-184-136)
(2026-11-09, `main` `df8e858b`, draft, not approved) pins main after PR 1222 and PR 1304,
qualifies BRD and PRD identifiers and decision record status, reads the simulator to
persistence to UI to Quality model to flag path from source, and records three tiny
local test observations plus the 184 results as historical observed with Git source
equivalence. No retained-value employee view or sensor-attributed flag was identified in
the inspected paths (a differently named path remains unverified); the registered
quality-evidence snapshot has permitted document metadata, Quality records and
checklists but no dedicated retained-sensor fields; the selected tests did not exercise
the full sensor-to-Quality-model journey (dated Qualification C1, 2026-11-09). Unmerged
#1288, #1292, #144, #189, #1295 and #1296 work is excluded. No new defect, closure or
approval is claimed; the recommendation is bounded continue with closure held.

The [SQL feature-recovery wave checkpoint](../architecture/cutover-evidence-pack.md#sql-feature-recovery-wave-current-main-checkpoint-2026-11-09-refs-440)
(2026-11-09, `main` `8d6f029c`, the PR 1308 squash, draft, not approved) proves by Git and
hash that the retained real-SQL results (priority 142, resident 91) imported the same
SQL implementation files as main, keeps them as historical observed, separates 18 hosted
check runs plus one status on the PR head, and records fresh targeted local unit results
at the current tree with one retained load-sensitive SQLite failure. No hosted check
executing the priority suite on SQL Server was identified. Source SQL merge is not full
demo acceptance; #1292, #81, #1240 and #440 criteria stay unclosed and the recommendation
is bounded continue with closure held. A dated C2 qualification in the same section
narrows the committed-versus-uncertain creation wording, restates the SQLite failure as
one in five executions then four passes (cause unknown, no waiver), and cross-references
a later #1292 diagnosis with 0 of 6 reproductions and an unconfirmed timing hypothesis.
A dated current-main preparation note in the same section records that `main` `3a9767d5`
now includes the merged #1240 lifecycle integration, which this historical SQL-wave record
(observed source `8d6f029c`) did not retest or accept, and holds the next lifecycle-wave
checkpoint trigger and closure hold.
A dated #1292 original-load note in the same pack records a second unchanged-source
diagnosis: 0 of 2 paired selections reproduced the failure, cause unknown, with four
bounded qualifications (recorder limits, unittest versus process timings, a 26-member
log manifest, and the observer-pair design). Counts are not aggregated with the earlier
0 of 6 or the original single failure; all #1292 criteria stay open and E5 is not authorized.
A further dated #1292 current-main note in the same pack records one bounded
validation on a disposable SQL Server: the priority module (142 tests) plus the two original
resident-control methods and their SQLite and in-memory parity, 148 tests, 67 on SQL Server,
0 skips and 0 failures at main `ba71894bb`. It does not retire the unknown startup cause,
accept SQL as a whole, waive a gate or tick any criterion; E5 stays unspent.
A dated qualification (Q1) in that subsection corrects the attribution of cleanup checks
(separately observed, not enforced by the verifier) and states the timeout-bound and local
image or endpoint limits of the run, without rewriting the original claims.
A dated #1292 before-fix subsection in the same pack records one paired run of unchanged
regression methods on a disposable SQL Server: the original source failed 4 of 5 selected methods
with the wrong-newest recommendation, and the current head passed 14 of 14 with 0 skips. It maps
the five literal criteria with open items, keeps the startup cause unknown, and ticks or closes nothing.

A dated #1314 comparison-count qualification in the same pack restates, from pinned Git
ranges, the final C2 comparison (17 paths, 700 additions, 0 deletions against `ef28d4da4`,
the 15-path figure being an intermediate tree) and the composition of the current-main
preparation additions (incoming main plus the new note, or inherited content plus the new
note), without a source change or any closure.

The [lifecycle and simulator controls checkpoint](../architecture/cutover-evidence-pack.md#lifecycle-and-simulator-controls-current-main-checkpoint-2026-11-09-refs-440-81-189-954-1292)
(2026-11-09, `main` `48350983`, draft, not approved) pins the merged PRs 1240, 1313, 1315,
1317 and 1318, proves by Git and a 642-file manifest that main's runtime source is the source
the retained 189 (13 states, 13 axe scans, 0 violations) and 954 (83 PASS plus one expected
negative control) browser runs exercised, and compares the BRD, PRD and ADR identities. It
confirms no new defect or refactoring, excludes the open chat receipts PR 1320 and #159, does
not satisfy the earlier lifecycle-wave trigger, and keeps closure holds, the live budget alert
and the whole #440 behavior validation obligation open.

The [integrated current-main journey checkpoint](../architecture/cutover-evidence-pack.md#integrated-current-main-journey-checkpoint-2026-11-09-refs-440-81-123-184-136)
(2026-11-09, `main` `2be660e9`, draft, not approved) pins the document identities and the
merged PRs through 1326 (now including the queue adapter 1141 and the chat receipts 1320),
records four final test processes A1, A2b, A3 and S1 (1205 discovered, 171 skipped; S1 is one nonqueued
disposable SQL Server run of the resident-decision class, 108 discovered, one by-design skip; the first failed A2
is separate), reuses the #1326 priority SQL campaign by source
identity with its limits, and maps each gap to its existing owner. It confirms no defect,
excludes #1288 and the #1258, #1259 and #136 Blob work, and keeps every closure hold. A same-day Q1 qualification appended to the pack states that S1 was selected without a prospective amendment, that S1 raw retention is unverified, that absence statements are bounded to inspected paths, and that PRD FR-016 and FR-017 are not resident or complaints IDs.

The [parent-topic Blob and Quality checkpoint](../architecture/cutover-evidence-pack.md#parent-topic-blob-and-quality-checkpoint-2026-11-09-refs-440-1288-1258-1259-136)
(2026-11-09, draft, local only) separates merged-main Blob observations at `main` `a04668ae` from
parent-topic Quality observations at local head `34838154` (PR 1331 unmerged, E8 unpublished),
reuses retained logs as historical (761 discovered, 100 skipped, the 861 figure is not
reproducible), and records one adverse local browser run of the Quality retained-sensor journey
(a stale check after the real-provider route was made unavailable in code). Quality is not merged-main
functionality; closure holds and the later merged-main requalification requirement stand.

A separate [merged-main qualification](../architecture/cutover-evidence-pack.md#merged-main-blob-and-quality-qualification-2026-11-09-refs-440-1288-1258-1259-136)
(2026-11-09, draft, local only) records `main` `1b7a1719b` (PR 1331 squash; tree equal to its final head
`f995774`), the five-file source delta since the parent topic, and one new local browser observation of the
corrected Quality check with its axe stage (exit 0, 30 checks, 0 axe violations, serious contrast
incompletes remain). The original red observation is preserved. Closure, live, model, assistive-technology
and human acceptance holds stand.

A further [Quality M2 qualification](../architecture/cutover-evidence-pack.md#quality-m2-current-main-qualification-2026-11-10-refs-440-1288-891-184)
(2026-11-10, draft, documentation only) records `main` `32221a845` after PRs 1331, 1339 (#891 accounting),
1341 (importer, unrelated, excluded) and 1342 (tracking-only evidence). It classifies the executed H2 SQL
observation as a dated local observation of the identical Core, API and Agents source, carries the errata
(#891 is included, no H2 peer or bytes, 29 passes plus one skip), keeps the adverse H0 and H1 results, and
holds closure, actual-model, Azure, human and release-authority gates open.

A [merged-wave checkpoint](../architecture/cutover-evidence-pack.md#merged-wave-checkpoint-2026-11-10-refs-440-149-153-1238-93-96-148)
(2026-11-10, draft, local) observes pinned `main` `da4f52abb` after PRs 1343 (staff-time copy), 1346 (resident
default-deny approval binding), 1345 (finance retained history and dependencies) and 1348 (four-image rebuild
adapter, fake builder): 699 targeted tests run, 562 pass, 137 skip executions (5 browser skips later run, 129 SQL Server opt-in, 1 Azure SQL opt-in, 2 backend exclusions; no external SQL service ran; counts corrected in C3, no unique total), none fail. A C3 addendum observes the later-merged PR 1351 empty-queue explanation. It
joins them to document-qualified BRD and PRD rows and keeps SQL Server, live rebuild, trusted resident binding,
actual-model and human approval gates unproven. Closure and approval holds stand.

A [discovery CLI checkpoint](../architecture/cutover-evidence-pack.md#discovery-cli-feature-increment-checkpoint-2026-11-10-refs-440-125)
(2026-11-10, draft, local) observes pinned `main` `0d262beee` after PR 1355 (#125 read-only synthetic
`discovery-demo` command): 65 focused Core tests pass, the command's JSON readback shows `NOT_READY`, company
connection `DENY`, `model_used` false and an empty human comparison, and no connect call or write-mode open was
traced. It is constructed-fixture evidence only; whole #125, Phase 0, actual comparison, model and human approval
gates stay unmet, and #440 and #125 stay open.

A [parent 149 coverage integration checkpoint](../architecture/cutover-evidence-pack.md#parent-149-coverage-integration-checkpoint-2026-11-10-refs-149-440-153-156-230-231-233-96)
(2026-11-10, draft, local) records a normal merge of `main` `d52f20a51` into the reviewed parent `ae4b20007`
with no conflict, and focused local API, Core, importer, static and Chromium checks that pass on the combined
source. It is constructed-fixture engineering evidence only; whole UX, WCAG, assistive-technology, human and
design acceptance, #156 M1, #1362 and PR 1371 stay with their owners, and #149 and #440 stay open.

A [served import-refusal post-integration checkpoint](../architecture/cutover-evidence-pack.md#served-import-refusal-and-exception-register-post-integration-checkpoint-2026-11-10-refs-440-73-135-1360)
(2026-11-10, draft, local) observes pinned `main` `1ee56da3a` after PR 1361: 172 focused Core, Importer and API
cases run (165 pass, 7 opt-in SQL Server skips), clean static checks and a constructed served story in which a
refused file transfers once, reaches only the configured steward and is counted but not shown to the operator. Earlier
af7b, 27dab and 1fab observations stay historical, the non-blocking #1360 stays unreproduced, and SQL Server,
served-browser, named-role, hosted exact-commit and human approval gates stay unmet; #73, #135 and #440 stay open.
An independent-review qualification (C5, 2026-11-10) states that only Importer typing ran (Core typing was not run) and
that the retained `E0` is a tailed summary with an author-attributed cause.

A nomination and UX integration wave checkpoint (2026-11-10) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#nomination-and-ux-integration-wave-checkpoint-2026-11-10-refs-440-130-149-153-156-1360-1362).
It pins `main` `65c2ab9d9` after PR 1381 and PR 1376, consumes two Root local runs on source-equal predicted trees
(tree differences only in the rubric score file), and traces the read-only nomination view against BRD, PRD and ADR
statuses without approving any. Azure observed is none; hosted exact-commit CI, assistive-technology, human, HVE and
whole-epic gates stay unmet. It is separate from the CSV-learning record; #130, #149, #440, #1360, #1362, #1383 and
#1384 stay open.

A Bicep public-simulation current-main checkpoint (2026-11-10) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#bicep-public-simulation-current-main-checkpoint-2026-11-10-refs-440-136-1288).
It pins `main` `0a6dc0b3f` after PR 1380, consumes Root local runs and a later image admission on a source-equal
auxiliary composition (tree difference only in the rubric score file), and traces the default-off, guarded,
one-replica, volatile opt-in lane against document statuses without approving any. Azure observed is none; the three
baseline policy typing errors stay unwaived; whole #136, #1288 and #440, live SQL, authentication, resident, model,
human and HVE gates stay unmet. The nomination and UX section stays historical and unchanged.

A Registry wave current-main checkpoint (2026-11-10) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#registry-wave-current-main-checkpoint-2026-11-10-refs-440-185-110-109-184-111-1288).
It pins `main` `6cc59776` (tree `eaf44bcd`) after PR 1393, reads the bounded keyless Azure IoT Hub identity-registry
adapter by read-only git at that pin, and carries forward the Root local runs on the reviewed candidate with
component-subtree equivalence only. Azure observed is none; actual device issuance, credential owner, secure storage,
teardown and live Hub, SQL, UI and model acceptance stay unproved; no Draft, in-review or proposed document, human or
HVE gate is approved. The declared parent (PR 1396) has since merged as `main` `eff05737`; this record keeps `6cc59776` as its
historical pin, notes equal `src`, `infra` and `tools` subtree ids on `eff05737`, and is a main-target candidate after an ordinary
merge. It is separate from the nomination and UX, Bicep and CSV-learning records;
#185, #110, #109, #184, #111 and #1288 stay open.

A sensor-review wave actual-main checkpoint (2026-11-10) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#sensor-review-wave-actual-main-checkpoint-2026-11-10-refs-440-109-111-184-1288).
It pins `main` `4c1b4099` (tree `75158203`) after PR 1404, which carried the #111 child (PR 1395, merged into the declared
parent, not main) into main, and traces the default-off, proposed-only, role- and consent-bounded sensor-review drafts
against document statuses without approving any. Root local runs executed on a staged tree, not a post-commit checkout or
main; `src`, `infra` and `tools` ids are equal and the only other difference is main's rubric score file. Azure, provider,
model and resident observed is none; whole #109 and #111 stay open, #132, #144 and inherited #1401 and #1402 are excluded,
and the recommendation is to continue. The aftercare checkpoint in PR 1405 is separate and was not on main when read (the original snapshot statement; PR 1405 merged as `ac962fe6` at 16:44:27Z, and its own section follows). A dated qualification in the pack section records the later ordinary merge of `main` `d79180309`, equal `src`, `infra` and `tools` ids, no fresh runtime claim and the preserved first witness `verify` exit 1. The publication hold stays: both witness chains (original `80643f6b`, `verify` exit 1; qualification `c21849e0`, `verify` exit 1 for a refused `research-open`) are QUALIFIED, as the dated publication qualification (C2) in the pack records with its external locators.

An aftercare integration current-main checkpoint (2026-11-10) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#aftercare-integration-current-main-checkpoint-2026-11-10-refs-440-89-133-134-1401-1402).
It observes PR 1400 merged as `main` `64c3f9191` (tree `8fbdaec7`), proves by direct tree comparison that the `src`, `infra`
and dependency inputs equal the tested candidate `b7e46b3be` while `.github` and main-only documents stay as on main, and
attributes the retained Core, API, SQL, static and browser results to the author's original commands, not to new runs on
main. The 77 authored paths are qualified against the 98-path review superset. Two inherited Mediums stay open, unfixed and
unwaived as #1401 and #1402; whole #89, #133 and #134 stay open and #132 is excluded. The recommendation is a bounded
CONTINUE for local #134 screen walkthroughs of the implemented staff-assisted surface only; it is not an approval, a tick or
live, model, resident, professional or release proof.

An aftercare numeric-order integrated-main checkpoint (2026-11-11) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#aftercare-numeric-order-integrated-main-checkpoint-2026-11-11-refs-440-1401-1402-134).
It observes merged PR 1456 (#1401, `a3862eed4`) on `main` `077ad5ad2` (`src` equal to the merged source), with 110 focused
core and API tests executed and 15 SQL Server variants skipped (not passes), and traces document-qualified BRD, PRD and ADR
rows for numeric restore order, intake persistence, manual path and human boundaries. The blank-document gap of #1402 is read
from source only, is not repaired on `main` and is owned by the unmerged PR 1458; whole #133, #134, #89 and #440 stay open.
The recommendation is a bounded CONTINUE; it is not an approval, a tick or SQL Server, HTTP-volume, live or release proof.
A dated follow-up in that section observes PR 1458 (#1402, `bc123235`) after merge on an exported `src` equal to current main
`97ec3f3c8` (91 focused JSON and SQLite tests, 15 SQL Server skips, 0 failures); the blank-document boundary is now observed
on main for constructed data, while the earlier pin text stays unchanged and whole #133, #134, #89 and #440 stay open.

A demo wave integrated-main checkpoint (2026-11-12) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#demo-wave-integrated-main-checkpoint-2026-11-12-refs-440-99-116-80-432-184).
It observes merged PRs 1465 to 1469 and 1473 (pin `bbb1d20cc`, `src` equal to fresh `main` `5ee8ac14c`) with 281 focused core
and API tests executed, 0 skipped and 0 failures after retained environment and invocation failures, records that the task
labels of the PRs do not match their actual content, keeps the 1465 proposal as draft candidate policy, and confirms no
defect. The recommendation is a bounded CONTINUE; it is not an approval, a tick or browser, Azure, live or release proof.

A post-153 integration checkpoint (2026-11-12) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#post-153-integration-checkpoint-2026-11-12-refs-440-153-134-184).
It covers merged PR 1470 (proposal cards) and PR 1475 (five-home runbook) on `main` `4074b44f3`, which the previous checkpoint's 281 tests excluded
(both merged after its tested pin and before its publication, see the accuracy note in the section): 145 focused tests executed, 92 SQL Server skips (not passes), a string-level runbook link check, no confirmed defect,
one static accessibility concern and two omissions routed to existing owners, and a bounded CONTINUE. It is local only and is
not browser, live, resident or approval evidence.

An [AC-034 to AC-043 disposition reconciliation](../architecture/cutover-evidence-pack.md#ac-034-to-ac-043-disposition-reconciliation-2026-11-12-refs-134)
(2026-11-12) gives the ten document-qualified PRD criteria of #134 criterion 2 one table with the register status, qualified
existing evidence, the unproven remainder, the work owner and a resume check. No criterion passes: six are partial and four
deferred, the register source is unchanged, and the record is not an owner-approved deferral, human or assistive-technology
acceptance, or a tick.

A post-fix-wave checkpoint (2026-11-12) is recorded in
[the cutover evidence pack](../architecture/cutover-evidence-pack.md#post-fix-wave-checkpoint-2026-11-12-refs-440-128-98-115).
It covers merged PRs 1481 (#128 paired source-completeness), 1483 (#115 ledger verifier failure marker) and 1482 (#98 held-export
open-issue freshness) on `main` `e155c88ed`: 90 focused unit and local HTTP tests plus the 61-test infra policy module executed,
0 skipped, lint and configured mypy clean, an invocation error retained, the original adverse qualifications preserved, no
confirmed defect, remaining risks routed to existing owners, and a bounded CONTINUE. It is local and synthetic only and is not
SQL Server, browser, hosted, Azure, retention-lock or approval evidence.

Scoped `#440` stabilization checkpoints (2026-11-15) for
[Epic #89](../architecture/cutover-evidence-pack.md#epic-89-scoped-stabilization-checkpoint-2026-11-15-refs-89-440)
(provider capacity, work orders, leaseholder Section 20 consultation guard, staff-mediated job packs, per-measure quality
acceptance, aftercare concern routing and lived-performance review, and bounded workspace script retry across closed children
`#90`, `#91`, `#92`, `#132`, `#133`, `#1384`, and `#1402`) and
[Epic #100](../architecture/cutover-evidence-pack.md#epic-100-scoped-stabilization-checkpoint-2026-11-15-refs-100-440)
(coordinator heatmap and funnel, prospective event progression, declared scenario forecasts, constructed-scenario manifest
integrity, management AI consumption economics, and AI-independent one-way evidence export packs across closed children
`#101`, `#102`, and `#103` plus stacked `PR #1641` tokenomics increments) are recorded at parent-topic pin
`74273202817f9068f9c55cb325b39df7879cba7b` (`origin/main` `5e0c7f74432ffce73cfeaa672e4e40a605ca6274`, merge-base
`61e1917dd075a8307f0fd436c42cc41f47906846`). They reconcile document-qualified `BRD`, `PRD`, and `ADR` requirements, verify
cross-cutting boundaries across 1,499 focused local unit and API test runs (recording opt-in SQL Server and Chromium skips
explicitly), confirm no new defect or refactoring need on either epic surface, record authorized Azure, human, and deferred
`#432` commercial tariff residuals, and recommend `continue` while keeping `#89` and `#100` open pending merge, hosted CI,
independent review, and owner closure.
For #144, the [deployed image audit](./research/issue-144-live-deployed-images-2026-11-19.md)
records 12 live containers as real digest-pinned references; pipeline provenance, tags and deployed hardening remain unproven.

The [old-image incomplete completion note](./research/old-image-incomplete-completion-1840.md) records per-criterion fixture evidence for issue 1840 (2026-11-18).

For #1274, the [release-download criteria proof](./research/issue-1274-live-release-download-criteria-2026-11-19.md) records the retained 504 log, real checksum verification and the unproven AWF and hosted-CI criteria.

Further 2026-11-19 live notes, all evidence only: [issue 108 re-check r2](./research/issue-108-live-r2-20261119-2026-11-19.md), [issue 120 time capture r2](./research/issue-120-live-2026-11-19-r2.md), [issue 126 protocol and benefits gates r3](./research/issue-126-live-r3-2026-11-19.md), [issue 146 monitoring status](./research/issue-146-live-20261119T154738Z-2026-11-19.md) (refreshed in [r6](./research/issue-146-live-20261119T160746Z-2026-11-19.md)) and [issue 440 criteria verdict](./research/issue-440-live-criteria-verdict-2026-11-19.md).
Further 2026-11-19 live notes, all evidence only: [issue 108 re-check r2](./research/issue-108-live-r2-20261119-2026-11-19.md), [issue 108 re-check 20261119T1621](./research/issue-108-live-20261119T1621-2026-11-19.md), [issue 120 time capture r2](./research/issue-120-live-2026-11-19-r2.md), [issue 126 protocol and benefits gates r3](./research/issue-126-live-r3-2026-11-19.md), [issue 146 monitoring status](./research/issue-146-live-20261119T154738Z-2026-11-19.md) and [issue 440 criteria verdict](./research/issue-440-live-criteria-verdict-2026-11-19.md).

* [Employee sensor charts demo evidence (issue 2193)](./research/demo-employee-charts/employee-sensor-charts-2193.md): dual-axis chart and map card gauges, local and live proof, 2026-11-21 wave 2.
Further 2026-11-21 evidence: [issue 2206 demo preflight proof](./research/issue-2206-demo-preflight-2026-11-21.md), the read-only preflight script with a live run, evidence only.
Further 2026-11-21 evidence: [issue 2190 gate flakes](./research/issue-2190-live-20261121-2026-11-21.md), reproduction, fixes and a per-criterion verdict for three gate flakes, evidence only.
Further 2026-11-22 evidence: [issue 2190 re-verification](./research/issue-2190-live-20261122-note.md), the three gate flake fixes re-run on current main with a per-criterion verdict, evidence only.
Re-verification r2: [issue 2190 merged flake fixes](./research/issue-2190-live-20261123T071426Z-note.md). Further 2026-11-23 evidence: [issue 2190 regression tests](./research/issue-2190-live-20261123-note.md), a behavioural slow-server test, a deterministic settle wait for the chat check and a stricter `_region_passed`, with a per-criterion verdict.
Browser regression test: [issue 2190 late_success browser test](./research/issue-2190-live-20261123T080144Z-browser-test-note.md), a real-browser reproduction of the gap before the list status.
Glued header: [issue 2190 log text before the next test header](./research/issue-2190-live-20261123T202218Z-glued-header-note.md), a parser fix with a regression test.
Re-verification 2026-11-26: [issue 2190 broken-pipe log noise](./research/issue-2190-live-20261126-note.md), three flake fixes re-run on current head and a test-handler traceback silenced.
Skills-load wait: [issue 2190 option-count race](./research/issue-2190-live-20261126T062859Z-note.md), a load-dependent race in the employee chat browser check fixed by waiting for the loaded state.

A [live receipt for issue 2202](./research/issue-2202-live-receipt-2026-11-21.md) records the deployed demo images, replica hardening receipts, the resident consent writer configuration and the owner checks for charts, gauges, consent and chat routing, with the half-of-homes target and resident hardening still unproven.

The [issue 2243 guard note](./research/issue-2243-guard-2026-11-22.md) records the second live probe on revision 0000025, the diagnosable ledger refusal states added to the resident AI path and a per-criterion table.

The [issue 2255 live re-check on revision 0000055](./research/issue-2255-live-r3-2026-11-23.md) repeats the safety queue probe on the current API revision (22 of 22 clocks, 0 unknown; read-only); the re-seed criterion stays owner-gated.

The [issue 2202 deployment receipt](./research/issue-2202-live-receipt-2026-11-23.md) records live image digests, hardening and revision health from the extended `tools/demo_preflight.py`; the image source commit stays unproven.
The [issue 2244 StartUp probe note, run 3](./research/issue-2244-live-r3-2026-11-23.md) shows the live API StartUp window (121 s) is shorter than the start-up lock retry budget (211 s), raises the Bicep window to 241 s with a pinning test, and gives the per-criterion table.

The [issue 2244 law store note, run 4](./research/issue-2244-live-r4-2026-11-23.md) shows the law store start-up took the SQL write lock on every boot, adds a read-only schema check with regression tests, and gives the per-criterion table.
The [issue 2255 live re-check, run 4](./research/issue-2255-live-r4-2026-11-23.md) repeats the safety queue probe on revision 0000055 (22 of 22 clocks, 0 unknown; read-only) with a per-criterion table; the re-seed criterion stays owner-gated.

The [issue 2255 live re-check, run 6](./research/issue-2255-live-r6-2026-11-23.md) repeats the safety queue probe on revision 0000058 (22 of 22 clocks, 0 unknown; read-only) and fixes the demo seeder `revert` so it removes a `noticed` date the seeder invented.

The [issue 2244 run 6 note](./research/issue-2244-live-r6-2026-11-24.md) shows revision 0000059 still took the write lock at three start-up steps on a populated store, records the fast paths and gives the per-criterion proven and unproven table.

The [issue 2244 run 7 note](./research/issue-2244-live-r7-2026-11-24.md) proves read-only that revision 0000061 carries the start-up retry and write-lock fast paths (matching file hashes), started in about 41 s with no restart or lock line and answers `/healthz` 200; the concurrent-writer and lock-holder criteria stay unproven for the demo.

The [issue 2244 run 9 note](./research/issue-2244-live-r9-2026-11-24.md) repeats the read-only proof on revision 0000067 (two replicas, restart count 0, `/healthz` 200, matching file hashes); the concurrent-writer and lock-holder criteria stay unproven for the demo.

The [issue 2244 run 15 note](./research/issue-2244-live-r15-2026-11-24.md) reproduces the held write lock on a throwaway copy of the demo database (old code failed at 211.2 s under a 300 s writer), finds `_migrate` as the remaining lock taker, and shows a read-only fast path starting in 1.7 s; C5 stays unproven.

The [issue 220 no-retaliation closure evidence](./research/issue-220-no-retaliation-closure-2026-11-24/README.md) maps the last unticked criterion to 23 passing tests and a non-mutating live route probe on the demo API.

The [issue 2320 note](./research/issue-2320-live-2026-11-24.md) profiles why GET /api/briefing took the SQL write lock three times per request, records the held-briefing cache fix, a pre-fix live baseline and a per-criterion proven and unproven table.

The [issue 2320 revision 0000061 re-check](./research/issue-2320-live-r2-2026-11-24.md) records the live briefing timings after the cache fix, the still-failing forecast endpoint, the chat call-cap hold and a per-criterion proven and unproven table.
The [issue 2303 note](./research/issue-2303-live-2026-11-24.md) records the live proof that GET /api/ai/report returns 200 on revision 0000061 and the Asset and board view loads the report, with a per-criterion proven and unproven table and the report latency finding.

The [issue 2320 revision 0000064/0000065 re-check](./research/issue-2320-live-r3-2026-11-24.md) records live forecast, briefing, retention and AI report timings after the forecast last-good fix, with a per-criterion proven and unproven table.

The [issue 2320 revision 0000067 re-check](./research/issue-2320-live-r4-2026-11-24.md) records live briefing, forecast, retention and AI report timings after the forecast release-reference fix, with a per-criterion proven and unproven table.

The [issue 2320 revision 0000069 re-check](./research/issue-2320-live-r5-2026-11-25.md) records that GET /api/briefing still logged 503 sql-write-lock-busy under shared use, the cause in the cache-miss recording step, and the local fix with a per-criterion table.

The [issue 2320 slow-GET cause note](./research/issue-2320-live-r8-2026-11-25.md) rules out cold start and SQL resume, ties the 2.1 to 16.4 s quiet briefing GETs to an uncached busy fallback, and records a 10 s cache of that answer with a test.

The [issue 2256 revision 0000068 re-proof](./research/issue-2256-live-2026-11-24b.md) records the live waiting list, queues and case card on revision 0000068, with a per-criterion proven and unproven table.

AI consumption economics: [issue 2302 live proof](./research/issue-2302-live-20261126T232328Z.md) shows the Overview card, with denominators, rendering Unknown rather than zero on the demo, tied to the existing core and API tests.

The [issue 2627 ledger read note](./research/issue-2627-perf-ledger-read-2026-11-30.md) records live `http-slow` timings, the ledger read root cause, the incremental read and index fix, and a per-criterion table (live speed-up unproven until deploy).

The [issue 2684 note](./research/issue-2684-live-2026-12-01.md) records why the funding-blocker chat answer on ZF-2025-0029 was withheld (the guard counted the case id digits as unsupported figures), the content-free `withhold_reason` receipt code and regression tests (not deployed), the stray crash-looping container on revision 0000287 that made `/healthz` slow (removed on revision 0000288), and a per-criterion proven/unproven table.

The [issue 2684 recheck note](./research/issue-2684-recheck-2026-12-01.md) records why the funding-blocker answer stayed withheld after PR 2685 (the model cited the wrong source and the rules fallback misread the full case id as another case), the `OTHER_CASE` fix with its regression tests (not deployed), the repeated stray-container revisions and a per-criterion proven/unproven table.

The [issue 2741 briefing note](./research/issue-2741-briefing-live-2026-12-02.md) records the live AI briefing defects (greeting as item 1, merged cases, no source references), the item-shaping fix with per-item case links and matched sources (not deployed), and a per-criterion proven/unproven table.

The [issue 2741 citations note](./research/issue-2741-briefing-citations-2026-12-03.md) records record-matched citations on AI briefing items (labelled by origin, never counted as verified) and its per-criterion proven/unproven table.
The [issue 2741 live verification note](./research/issue-2741-live-verify-2026-12-03.md) records the live check of demo revision 0000313 (briefing, chat sources, alerts panel, App Insights spans and a staff grounding rerun) with a per-criterion table and follow-ups.

The [issue 2741 live round 2 note](./research/issue-2741-live-r2-2026-12-03.md) records the live re-probe of revision 0000324, the multi-id marker defect that withheld briefing sources, its fix and a per-criterion table.

The [issue 2741 live round 3 note](./research/issue-2741-live-r3-2026-12-03.md) records the live proof on revision 0000328 that the multi-id marker fix restores record-matched sources on briefing items, with telemetry, regression tests and a per-criterion table.

The [issue 2736 live verification note](./research/issue-2736-live-verify2-2026-12-03.md) records the live check of demo revision 0000314 (case chat withholds, App Insights spans, staff grounding 0 of 6), the local fallback and limitation fixes, and a per-criterion table.

The [issue 2736 revision 0000315 note](./research/issue-2736-live-verify3-2026-12-03.md) records the live re-check (case chat withholds persist, Read saved document works, staff grounding 0 of 6), the isolation-withheld mechanism and a log-only gate diagnostic, with isolation unchanged.

The [issue 2771 email draft note](./research/issue-2771-email-draft-2026-12-03.md) records the case-grounded Draft with AI on the Resident tab, the Send Email Outlook compose link (client-side, no auto-send), local Playwright proof, the live demo baseline and its per-criterion table.

The [issue 2771 live verification note](./research/issue-2771-live-verify-2026-12-03.md) records the live Playwright check of Draft with AI and Send Email on revision 0000331, one chat round, App Insights spans and the staff grounding eval (2 of 6), with a per-criterion table.

The [issue 2771 live re-proof note](./research/issue-2771-live-2026-12-07.md) records the live check on revision d646b8c2dd0 including the `to` key, the demo release gap for the `message` task and its fix, and a per-criterion table.

The [issue 2771 live note of 2026-12-08](./research/issue-2771-live-2026-12-08.md) records the live model-written draft and Send Email deep link on revision 0000371, a model draft that dropped the contractor part, a prompt hardening and a per-criterion table.

The [issue 2741 live round 7 note](./research/issue-2741-live-r7-2026-12-04.md) records a live re-probe of the My Cases briefing on revision 0000332 (rules path; model dispatch held), two briefing fixes with tests and a per-criterion table.

The [issue 2741 live round 14 note](./research/issue-2741-live-r14-2026-12-06.md) records a live AI-path proof on revision 0000357, an open-safety count check with a test and a per-criterion table.

The [issue 2741 live round 18 note](./research/issue-2741-live-r18-2026-12-06.md) records a live proof on revision 0000364, a greeting lead-in still on item 1, a fix with a test and a per-criterion table.

The [issue 2770 live round 11 note](./research/issue-2770-live-r11-2026-12-06.md) records live alert-panel proofs on revision 0000357, an assistant alert-context fix with tests and a per-criterion table; AI alert help stays unproven live.

The [issue 2870 Log Analytics cost note](./research/issue-2870-log-analytics-cost-2026-12-05.md) records the measured 24 hour ingestion by table, the development-only SQL audit minimum, 31 day retention for tables without AI records, the Basic Logs decision, the ingestion warning alert and a per-criterion table.

The [issue 2741 live round 22 note](./research/issue-2741-live-r22-2026-12-06.md) records a live re-check, a fix for the record-busy briefing fallback and a per-criterion table.
