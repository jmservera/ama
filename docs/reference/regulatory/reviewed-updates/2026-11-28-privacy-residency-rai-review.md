---
title: Privacy, UK Residency and Responsible AI Presentation Review
description: Dated official-source checks and proposed presentation interpretations, with legal and operational acceptance pending
ms.date: 2026-12-06
ms.topic: reference
---

## Status and scope

This reviewed update supports the capstone presentation. It preserves the
September snapshots and the [1 November applicability review](./2026-11-01-adm-ai-act-applicability-review.md).
Legal and DPO applicability, lawful-basis and real-data acceptance remain
pending. No live control or deployment changes follow from this document.

The [company profile](../../research/company/company-profile-research.md)
records owner-confirmed not-for-profit status. Exact legal form, charity status
and registration remain unknown. RSH duties depend on registered-provider and
jurisdictional applicability, not simply on being not-for-profit.

## Sources checked on 28 November 2026

| Source | Classification, section and source date | Current reading and limits |
| --- | --- | --- |
| [UK GDPR](https://www.legislation.gov.uk/eur/2016/679/contents), [Article 5](https://www.legislation.gov.uk/eur/2016/679/article/5), [6](https://www.legislation.gov.uk/eur/2016/679/article/6), [9](https://www.legislation.gov.uk/eur/2016/679/article/9), [25](https://www.legislation.gov.uk/eur/2016/679/article/25), [35](https://www.legislation.gov.uk/eur/2016/679/article/35), [22A](https://www.legislation.gov.uk/eur/2016/679/article/22A) and [22C](https://www.legislation.gov.uk/eur/2016/679/article/22C) | Consolidated legislation; Regulation 2016/679 as amended, checked 2026-11-28. The earlier review records ADM commencement on 2026-02-05 | Principles, lawful basis, special-category conditions, protection by design and likely-high-risk DPIAs apply. Current ADM provisions distinguish solely automated significant decisions from meaningful human involvement and provide covered-decision safeguards. No approval of Zava's processing follows |
| [RSH Transparency, Influence and Accountability Standard](https://www.gov.uk/government/publications/transparency-influence-and-accountability-standard) | Regulatory standard for relevant registered providers in England; publication updated 2026-10-01, including STAIRs | Accessible service/decision information and tenant accountability do not mean unrestricted resident-record disclosure. Zava's exact applicability remains unconfirmed |
| [ICO international-transfer guide](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/a-guide-to-international-transfers/) and its restricted-transfer compliance chapter | Official guidance; updated 2026-01-15 | Restricted transfers may use adequacy, appropriate safeguards with the required data protection test/TRA, or an applicable derogation. UK GDPR is not a blanket UK-only storage/processing rule |
| [ICO automated-decision guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/automated-decision-making/) | Draft consultation at retrieval; publication date not established in this check | Useful review context, not final guidance or a replacement for current legislation. Earlier failure/unknown-guidance evidence remains historical |
| [Microsoft deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) and [regional model catalog](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) | Provider technical documentation; current pages checked 2026-11-28, not a contract or quota receipt | Standard and regional provisioned inference process within the selected geography. The Standard/Regional Europe table lists gpt-4.1-mini for UK South; subscription quota and activation were not established. Global Standard is separate; EU DataZone is not UK |
| [Microsoft model data privacy](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy) | Provider processing/monitoring documentation; current page checked 2026-11-28 | Model training restrictions, inference location and provider access are separate assurances. The stated reviewer-location guarantee covers EEA resources, not UK. Modified Abuse Monitoring has a future-change notice for models made available on/after 2026-11-01, with at least 30 days notice; do not promise permanent coverage |

Source and retrieval dates are distinct. Dynamic consolidated legislation and
provider pages do not establish the publication date of every displayed change.
The original checks and table-context evidence are retained in the
[research record](../../research/reports/2026-12-04/tracking-retirement/evidence/research/2026-11-28/capstone-privacy-residency-rai-research.md).

## Presentation interpretation

Useful transparency means that residents can understand the service, who owns
the next action and how to challenge a decision. Own-case access must protect
other households. Not-for-profit status alone creates neither unrestricted
disclosure nor a universal Article 9 condition.

The proposed customer policy is UK application/storage and UK Standard-model
inference. Standard is public-Azure regional processing, potentially across
regions within the selected geography; it is not on-premises Foundry Local.
The [architecture analysis](../../../architecture/environment-region-quota-strategy.md)
retains the GlobalStandard default, independently selectable SQL/AI locations
and Sweden Central option. No current UK-only deployment was attested.
Identity, support/remote access, logs, backups, abuse monitoring and the control
plane need separate data maps and contract checks.

UK hosting does not establish lawful processing. A real service needs a
documented lawful basis, data minimisation, approved retention and rights
handling, with a DPIA where likely high risk requires it. Health information
can be special category; not every vulnerability datum is. Works consent and
monitoring choice are distinct from the lawful basis for data use. The
[draft DPIA](../../research/chat-memory-dpia.md) does not approve real data.

AI prepares suggestions, drafts and review flags. A competent, authorised
human needs relevant evidence, time and discretion to correct or reject before
applying a consequential decision, with reasons and applicable challenge
routes. An accept button or later spot check alone is insufficient. Resident
consent, professional/safety judgement, funding approval and independent
quality acceptance remain separate. The suggestion-only product policy is a
stronger design choice, not a claim that UK GDPR prohibits all automation.
The [RAI review](../../research/rai/project-rai-review.md) is partial engineering
evidence, not operational fairness, safety or privacy acceptance.

## Review and activation gates

Change likelihood is High for ADM guidance, model availability/lifecycle and
provider monitoring; Medium for transfer guidance and RSH interpretation.
Check monthly and before real-data deployment or external assurance. Increase
to weekly around announced changes or consultation deadlines.

Legal and the DPO must confirm jurisdiction, processing purpose/basis,
special-category conditions, transfers, rights and DPIA outcomes. Digital must
attest the actual service/model locations and provider terms; Programme,
Engagement, Safety, Finance and Quality must accept the human review and
resident routes within their decision rights. Until then, presentation
wording is a proposal and the demo remains constructed-data evidence.

## Owner-note follow-up (6 December 2026)

The owner asked for answers to the questions added to the PowerPoint notes.
The [source manifest](../../../capstone/source/slides.json) preserves those
annotations and separates the dated answers from the existing speech and
technical evidence. No tenant, deployment, model or operational authority
changed. The earlier checks above remain dated history.

### Microsoft 365 storage and UK processing

An Excel file does not establish UK residency. For SharePoint/OneDrive files,
the tenant administrator must check both Current Geography and Committed
Geography in Settings > Org settings > Organization profile > Data location.
Applicable terms, Multi-Geo and incomplete migrations can affect the result.
The storage card does not attest every processing or support location.
Actual customer settings were not supplied or inspected.

The proposed Azure policy remains UK application/storage and geography-bound
Standard inference. The deployment and privacy pages allow processing between
regions within that geography. The regional catalog introduction's narrower
region-only sentence is not used as a single-region guarantee. GlobalStandard,
provider support, identity, logs, backups, abuse monitoring and the control
plane need separate checks. The provider's EEA reviewer-location guarantee
does not establish a UK reviewer-location guarantee.

Current UK GDPR Article 44A permits transfers through applicable approval,
appropriate safeguards or a specific derogation, subject to the other GDPR
provisions and restrictions. Article 44 was omitted on 5 February 2026. UK-only
hosting is the proposed customer policy, not a blanket statutory requirement;
minimising the amount transferred does not itself establish a lawful transfer.
Legal/DPO must approve the service-specific interpretation and data map.

### UK South Standard catalog, with lifecycle limits

The official Standard/Regional Azure OpenAI table marks these UK South cells:

| Model | Version | Use |
| --- | --- | --- |
| `gpt-4.1-mini` | 2025-04-14 | Text generation |
| `gpt-4o` | 2024-11-20 | Text generation |
| `text-embedding-3-large` | 1 | Embeddings |
| `text-embedding-ada-002` | 2 | Embeddings |

This is a catalog list, not proof of an offer that the customer can deploy now.
GPT-4.1 nano is not listed in that UK South Standard table. GlobalStandard and
Regional Provisioned rows are different offers; embeddings do not replace the
conversational model.

The current lifecycle schedule calls `gpt-4.1-mini` deprecated, restricting
new-customer access at subscription level. Its footnote 3 explicitly says that
already-retired Regional Standard offers remain retired, despite later dates
for active offers. Catalog cells and general retirement dates therefore do
not settle exact SKU/version eligibility. Digital must verify lifecycle,
subscription access, quota and successor quality before choosing a model.
No model was selected or switched in this review.

### Significant solely automated decisions

Article 22A defines a solely automated decision by the absence of meaningful
human involvement. A significant decision has a legal or similarly significant
effect on the person. Article 22B restricts significant solely automated
decisions involving special-category data, subject to its explicit-consent or
specified contract/law plus Article 9(2)(g) conditions. Article 22B(4) also
excludes reliance on Article 6(1)(ea). Article 22C requires information,
representations, human intervention and contest.

S.I. 2026/82 regulation 2(j) commenced section 80 on 5 February 2026 so far as
not already in force. Regulation 5 preserves earlier covered decisions.
These rules do not prohibit all automation.

The inspected [helper registry and review code](../../../../src/core/src/zava_forward/core/assistants.py)
prepare evidence and update proposal/review state. Review binds a declared
human source check to the current task source signature; it does not perform
a fresh legal-source check. Accepting a proposal does
not itself change consent, appointments, funding or quality acceptance.
The conditional autonomous Quality flag requests review, without accepting,
paying, diagnosing or changing ranking.

That source boundary does not prove no live workflow qualifies. Include
deterministic ranking, allocation, eligibility, safety holds/releases and
booking/cancellation in the decision map. This review recommends evidence,
authority, time and discretion before the consequence takes effect. A nominal
button or retrospective spot check does not by itself prove meaningful
involvement. Actual workflow effects and reviewer
practice remain for Legal/DPO and the accountable service owners to assess.

### Fresh source checks

The checks below were attempted on 2026-12-06; each row records retrieval
or failure. Provider documentation is technical evidence, not a contract,
quota receipt or deployment attestation. Publication/update metadata is
distinct from the retrieval date.

| Source | Classification and source date/version | Scope and limit |
| --- | --- | --- |
| [Microsoft 365 residency](https://learn.microsoft.com/en-us/microsoft-365/enterprise/m365-dr-what-is-data-residency?view=o365-worldwide), [SharePoint/OneDrive](https://learn.microsoft.com/en-us/microsoft-365/enterprise/m365-dr-service-spo?view=o365-worldwide) and [Data Location card](https://learn.microsoft.com/en-us/microsoft-365/enterprise/m365-dr-data-location-card?view=o365-worldwide) | Provider documentation; updated metadata 2026-11-24, 2026-10-08 and 2026-10-08 respectively | Service/tenant commitments and the storage check, not actual customer settings |
| [Regional model catalog](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability?pivots=standard) | Provider catalog; updated metadata 2026-10-19; Standard/Regional, Europe, UK South column | Exact model/version cells; not proof of a creatable deployment |
| [Deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) and [model privacy](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy) | Provider documentation; updated metadata 2026-08-12 and 2026-06-05 | Geography-bound Standard inference and separate monitoring/access limits |
| [Lifecycle](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) and [retirement schedule](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule) | Provider documentation; updated metadata 2026-11-24; Azure OpenAI table and footnote 3 | Deprecated/new-subscription restrictions and already-retired Standard warning |
| [Articles 22A](https://www.legislation.gov.uk/eur/2016/679/article/22A), [22B](https://www.legislation.gov.uk/eur/2016/679/article/22B), [22C](https://www.legislation.gov.uk/eur/2016/679/article/22C) and [44A](https://www.legislation.gov.uk/eur/2016/679/article/44A) | Consolidated legislation; Regulation 2016/679 as amended, latest available text on retrieval | Current definitions, restrictions, safeguards and transfer principle; no legal approval |
| [S.I. 2026/82 regulation 2](https://www.legislation.gov.uk/uksi/2026/82/regulation/2/made) and [regulation 5](https://www.legislation.gov.uk/uksi/2026/82/regulation/5/made) | Statutory instrument, original as-made text, 2026 | Section 80 commencement and saving for earlier covered decisions |
| [ICO ADM guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/automated-decision-making/) and [transfer guide](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/a-guide-to-international-transfers/) | Retrieval attempts returned HTTP 403 | No fresh guidance status or content review claimed; current law was retrieved directly |

Change likelihood remains High for model lifecycle and ADM guidance. Recheck
the exact service/model offer before deployment and the law/guidance before
consequential use. Tenant geography, model activation, live reviewer behaviour
and formal Legal/DPO acceptance remain open.

### Source-note validation

These are the initial checks, before the 6 December delivery rebuild.

Direct checks preserved all five imported annotations and the existing
baseline notes, speech, timing and order; three focused source/route tests
passed. The 36-test capstone suite retains one speaker-script mismatch on the
committed source/package baseline. Updated source against that package has
the same failure set. The owner-saved PowerPoint additionally fails native
part/relationship checks, with nine failures and one error in total. It was
not rewritten or regenerated. These checks do not establish presentation,
legal or live-service acceptance.

### Generated delivery validation

The subsequent 6 December rebuild uses the canonical manifest and native
baseline, not the owner-saved package. It preserves all 28 owner/answer
paragraphs across the five annotated pages and one pitch clock per slide.
Only five note XML parts differ from the committed delivery; visible slides,
media, order and timing are unchanged.

Native PowerPoint exported the matching 66-page PDF. All 122 internal jump
destinations and their hit-region intersections match the candidate. The
[publication evidence](../../research/reports/2026-12-06/capstone-owner-notes/rpi/)
retains the original research and validation records. Tenant, legal and live
acceptance questions remain open.
