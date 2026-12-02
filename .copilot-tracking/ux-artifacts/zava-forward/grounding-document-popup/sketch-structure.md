<!-- markdownlint-disable-file -->
---
title: Grounding document popup structure
description: Proposed employee-workbench reader for the saved document behind an agent source
ms.date: 2026-12-01
ms.topic: reference
---

## Artifact Context

* Project: zava-forward.
* Subject: Grounding document popup.
* Mode: sketch-structure.
* Status: partial. The requested structure is recorded; proposed interaction details need human review and full-document retrieval remains unresolved.
* Sources: the owner's request on 2026-12-01 and subsequent selection of "Whole saved document, opening at the cited passage"; the source files and design guidance identified below.
* Output boundary: a structure proposal, not application implementation, a rendered wireframe or accessibility acceptance.
* Workstream: continue feat/agent-reference-grounding. Existing staged and unstaged work is unchanged; no commit, push or external publication is performed.

## Observed

* Source-code observation, not a usability observation: [regulatorySources](../../../../src/api/src/zava_forward/api/web/chat.js) currently links reference IDs to provision records in a new tab.
* Source-code observation: [assistantProposal](../../../../src/api/src/zava_forward/api/web/assistants.js) displays finding source IDs as text and exposes the captured evidence in technical details.
* Source-code observation: [ReferenceGrounding](../../../../src/core/src/zava_forward/core/reference_grounding.py) provides bounded excerpts with provision IDs, saved versions, hashes, dates and source caveats. Its link identifies an individual provision, not a whole-document reader.
* Source-code observation: [LawStore](../../../../src/core/src/zava_forward/core/lawstore.py) keeps versioned source files separately from individual provisions. The inspected provision route does not return the whole saved file.
* Source-code observation: the expanded map in [app.js](../../../../src/api/src/zava_forward/api/web/app.js) already uses an in-page overlay and restores the previous context when closed. This supplies internal interaction lineage, not proof that the proposed reader works.
* The owner-selected [design system](../../../../docs/reference/research/ux/design-system.md) retains Fluent 2 foundations, the existing workbench theme and native-control patterns. The [content standard](../../../../docs/reference/research/ux/content-standard.md) requires plain labels and explicit recovery messages.

## Reported

* R1, owner request: show a referenced grounding document on top of the employee interface, with scrolling, copying and an easy way to close it and continue using the agents.
* R2, owner request: transform Markdown into HTML to improve reading.
* R3, owner decision: show the whole saved grounding document, opening at the cited passage, rather than only the excerpt.

## Assumed

* A1, proposed entry: selecting a reference in Employee assistant answers or specialist findings opens one shared in-page reader. This preserves the existing source-checking task without navigating away. Owner review must confirm the entry points.
* A2, proposed interaction: a persistent, text-labelled Close button and Escape close only the reader. Closing retains the conversation, unfinished message, selected case and prior scroll position. Keyboard and focus behavior belongs to the accessibility capability and requires runtime validation.
* A3, proposed copying: normal text selection remains available, alongside a Copy document action that copies readable plain text with the source title, saved version, reference ID, dates and caveats. It does not copy markup or claim the source is approved.
* A4, proposed presentation: retain the workbench's Fluent 2 foundations. Use a quiet reading surface, a dimmed background and an independently scrolling document body. On narrow screens the reader uses the available screen while preserving Close.
* A5, proposed safe rendering: format the saved Markdown without summarising or rewriting it. Retrieved text must not execute content, embed active forms or load remote media. This is a proposed display boundary, not a completed security review.
* A6, proposed source integrity: show the exact saved version behind the selected reference, never silently substitute the latest version. Opening, reading or copying does not record human verification, activate a rule, call a model or change the case.
* A7, proposed supporting controls and feedback: offer Return to cited passage, Open official source and Retry only in the states described below. Feedback stays inside the reader.
* These are design proposals, not observed staff preferences. Review the structure with the owner, then validate the implemented reading and return task with participants before making usability claims.

## Unresolved

* U1, engineering: define an authorised, version-specific whole-document read operation. Confirm how the saved file, document version and cited provision are bound and checked. Do not invent a working endpoint in the UI.
* U2, product and engineering: full source text and permitted metadata must be available to the signed-in employee without widening role or source permissions.
* U3, source owner: confirm which saved documents may be displayed and copied. "Whole saved document" means the complete stored copy, not a claim that the collection holds a complete legal instrument or licensed standard.
* U4, engineering: establish a reliable mapping from the cited provision to a location in the rendered whole document. If it cannot be mapped, say so rather than highlight a guessed match.
* U5, owner: confirm A1-A7. They are proposals beyond the explicit content and interaction requirements in R1-R3.
* U6, accessibility: validate opening, reading, copying and closing over the existing chat overlay, including focus recovery, keyboard interaction, announcements and adaptive display. No conformance assessment has run.

## Surface Scope

| Surface | Intended user outcome | Entry context | Source boundary |
| --- | --- | --- | --- |
| Grounding document reader | Inspect and copy the saved source behind an agent statement, then return to the same conversation | Select a reference in Employee assistant or a specialist finding | Reported R1-R3; proposed entry points A1. Read-only saved Markdown references only. Uploaded case-file previews, editing, document approval and live legal-currentness checks are outside scope. |

## Surface Composition

| Surface | Region | Order | Content purpose | Control or content element | Visible label or affordance | Applies in state | Basis and source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reader | Background | Behind reader | Keep the current case and assistant present without allowing accidental background actions | Dimmed, inactive underlying workbench | Existing conversation remains visible behind the reader | All open states | Reported R1; Assumed A2, A4 |
| Reader | Header | First | Identify the source and keep the exit available while reading | Saved document title and persistent text-labelled close control | Document title; Close | All open states | Reported R1, R3; Assumed A2 |
| Reader | Source summary | After header | Distinguish the saved version from current legal authority | Saved version, retrieval date, completeness and short status notice | Saved version; Retrieved; Complete saved copy or Partial source copy, according to recorded metadata | Loaded and limited states | Observed ReferenceGrounding metadata; Assumed A6 |
| Reader | Source summary | Before document | Preserve important caveats even when the document is formatted attractively | Plain-text source warning | Saved reference copy. Current legal applicability has not been verified. Preserve additional recorded source caveats. | Loaded and limited states | Observed existing reference notice; Assumed A6 |
| Reader | Actions | Before document | Copy the document or return to its cited location without searching manually | Copy document action; Return to cited passage action when its location is known | Copy document; Return to cited passage | Ready; copied; copy failed | Reported R1, R3; Assumed A3, A7 |
| Reader | Main | Primary reading area | Read the entire held version as formatted content | Independently scrolling document with headings, paragraphs, lists, quotations, links, tables and code blocks | Whole saved document; a text-labelled Cited passage marker at the referenced location | Ready; copied; copy failed; limited | Reported R1-R3; Assumed A4-A6 |
| Reader | Main | At the reference location | Make the cited part identifiable without making the rest of the document disappear | Cited passage marker and restrained emphasis that does not alter document wording | Cited passage | Ready when mapping is verified | Reported R3; Assumed A4, A6; U4 |
| Reader | Source details | After document | Let the employee inspect the record and distinguish the publisher's page from the held copy | Source title, reference ID, saved version, recorded dates, review state, completeness, hash and publisher link when available | Source details; Open official source (new tab) | Loaded and limited states | Observed available metadata; Assumed A6, A7 |
| Reader | Feedback | Beside relevant action or in the main area | Explain loading, failed retrieval or failed copying without hiding Close | Short progress, success or actionable error text | State-specific wording below | Loading; copied; unavailable; copy failed | Assumed A3, A7; observed content standard |

## Interaction States

| Surface | State | Entry condition | Available controls | Information conveyed | Exit condition | Basis and source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reader | Closed | No reference selected, or reader dismissed | Reference entry points | The employee can continue with the agent | Select a reference | Reported R1; Assumed A1-A2 |
| Reader | Loading | A reference is selected and its exact saved document is being retrieved | Close; copying unavailable | Loading saved document. Do not leave a previous document visible under a new title. | Verified content arrives, retrieval fails or reader closes | Assumed A6-A7 |
| Reader | Ready | The authorised saved version and cited location are available | Close; selection and ordinary copy; Copy document; Return to cited passage; available source link | Whole saved copy, with the cited passage initially in view and source identity retained | Copy, scroll, follow a source link or close | Reported R1-R3; Assumed A2-A7 |
| Reader | Limited | The saved copy is partial, the cited location cannot be mapped, or formatting fails | Close; selection/copy of available content; available source link; no return-to-passage action when location is unknown | Explicitly name the limitation. A partial saved source must not look complete. A formatting failure must be labelled before showing plain text. | Close or a separately retried successful load | Observed source completeness caveats; Assumed A5-A7; U3-U4 |
| Reader | Copied | The clipboard operation reports success | Existing reading and close controls | Document text and source details copied. Keep the document open and at the same place. | Continue reading, copy again or close | Reported R1; Assumed A3 |
| Reader | Copy failed | Copy permission is denied or the clipboard operation fails | Close; ordinary selection and manual copy; retry Copy document | Copy failed. Select the text and use your usual copy command. Owner: you, the signed-in employee. | Manual copy, successful retry or close | Assumed A3, A7; observed content standard |
| Reader | Unavailable | The requested version is missing, denied, expired or cannot be verified | Close; Retry for recoverable loading failure; existing sign-in recovery when appropriate | This saved document could not be opened. Follow the specific returned recovery advice. Do not substitute another version or disclose denied content. | Successful permitted retry or close | Assumed A6-A7; U1-U2 |

## State Transitions

| Surface | From state | User action or event | To state | Surface change or feedback | Unresolved behavior | Basis and source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reader | Closed | Select a source reference | Loading | Open above the existing employee and agent surfaces, retaining the underlying task | Exact entry-point coverage awaits owner confirmation | Reported R1; Assumed A1-A2 |
| Reader | Loading | Exact authorised version and cited location arrive | Ready | Render the full saved Markdown as HTML and position the cited passage in view | U1, U2, U4 | Reported R2-R3; Assumed A5-A6 |
| Reader | Loading | Only a partial held copy is available, no exact cited location can be found, or formatting fails | Limited | State the limitation explicitly; show the stored content without inventing missing text or a passage match | U3-U4 | Reported R3; Assumed A5-A7 |
| Reader | Loading | Missing version, denial, session expiry, integrity failure or service error | Unavailable | Replace progress with the specific reason and a permitted next action; keep Close available | Engineering owns distinct responses and recovery | Assumed A6-A7; U1-U2 |
| Reader | Ready or limited | Scroll or select text | Same state | Scroll only the reading surface; keep Close visible; ordinary copying stays available | Accessibility validation pending | Reported R1; Assumed A2-A4 |
| Reader | Ready, limited or copy failed | Choose Copy document | Copied or copy failed | Copy only available document text plus source details and limitations; report the actual outcome | Clipboard behavior needs browser validation | Reported R1; Assumed A3 |
| Reader | Ready or copied | Choose Return to cited passage | Ready | Move within the same document, not to another page | Mapping must be exact, U4 | Reported R3; Assumed A7 |
| Reader | Unavailable | Choose Retry when permitted | Loading | Clear the failure and retry the same saved version | No automatic latest-version substitution | Assumed A6-A7 |
| Reader | Any open state | Choose Close or press Escape | Closed | Dismiss only the document reader; return to its opener with the case, conversation, unfinished input and scroll positions intact | Accessibility capability must validate recovery when an opener no longer exists | Reported R1; Assumed A2 |
| Reader | Any open state | Select text then release the pointer over the dimmed background | Same state | Do not dismiss the reader or lose the selection through backdrop interaction | Backdrop does not serve as the only or default close action | Assumed A2-A3 |
| Reader | Loading | Close before retrieval completes | Closed | A late response must not reopen the reader or replace a later document selection | Request lifecycle is an engineering concern | Assumed A2, A6 |

## Rendering and Meaning Boundaries

* Reported R2: Markdown becomes readable HTML. It remains source text, not an AI summary. Headings, list order, table values, quotations and code must retain their meaning.
* Assumed A5: raw active HTML, scripts, embedded forms and remote media are not executed or loaded. Unsafe links remain readable text rather than actions. Document content cannot imitate workbench controls or restyle the surrounding interface.
* Assumed A4-A5: long URLs wrap; wide tables and code can scroll within their own content area. Document content must not push Close out of reach or widen the whole employee page.
* Reported R3 and Assumed A6: the full saved document can contain more material than the bounded excerpt sent to the model. Do not imply the model read the entire document. The Cited passage marker identifies its reference location, not proof that every displayed sentence supported the answer.
* Observed source boundary and Assumed A6: retain partial-source, historical, review and other recorded caveats. A stored standards overview is still an overview, not the licensed standard. Showing it does not establish current applicability.
* Assumed A6: no new model call, case action, approval or verification is triggered by opening, copying or closing a source.

## Existing Design Intent References

| Surface | Existing record or intent identifier | Relationship to this structure |
| --- | --- | --- |
| Reader | None supplied | No record or identifier is invented. Technical behavior and any later build-checkable record remain owned by accessibility. |

## Validation and Next Action

This is a documentation-only structure proposal. No application files were changed, and no popup, Markdown renderer, clipboard interaction or whole-document endpoint was implemented.

The current Web Interface Guidelines source was retrieved on 2026-12-01 to inform the proposal. Repository Fluent 2 and plain-content decisions take precedence over conflicting generic typography or wording preferences. No web-code review, browser check, usability study or conformance assessment is claimed.

Next action: the owner reviews A1-A7 and the structure. Implementation-facing flow and technical recovery detail can then consume this asset through an explicit prepare-handoff request. Whole-document access, source integrity, safe Markdown rendering and runtime accessibility validation remain engineering and review work, not completed features.

## Human Review

> [!CAUTION]
> **Disclaimer:** This agent is an assistive coaching tool only. It does not conduct user research, observe stakeholders, or speak for the people whose problems you are designing for, and it does not replace primary research, direct stakeholder contact, design review, or product and strategy decision authority. Personas, problem statements, journey maps, empathy maps, concept tests, and other Design Thinking artifacts produced with this tool are scaffolding for your own research and synthesis — not substitutes for real stakeholder voice or observed behavior. Validate all AI-generated assumptions, personas, themes, and insights against actual stakeholders before treating any Design Thinking artifact as a basis for product, design, or strategy commitments. Outputs from this tool do not constitute validated research findings or design approval.

- [ ] Reviewed and validated by a qualified human reviewer
