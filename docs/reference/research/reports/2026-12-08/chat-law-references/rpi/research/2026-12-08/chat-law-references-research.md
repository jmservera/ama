<!-- markdownlint-disable-file -->
---
description: Evidence for restoring employee assistant access to LawStore references
ms.date: 2026-12-08
---

# Task Research: Chat law reference controls

| Field | Value |
| --- | --- |
| Date | 2026-12-08 |
| Researcher | RPI Agent, direct investigation |
| Output mode | convergence |

## Executive Summary

Employee chat has no general law-store link. It offers a saved-document control
only when an answer cites a valid versioned provision. The supplied replies
cite reference/status or no regulatory source, so no document control appears.
Research is complete. A persistent route to the existing viewer addresses this
UI gap without inventing a citation or changing retrieval.

## What You May Not Know

An answer can contain a regulatory status notice without citing a provision.
That distinction must remain visible.

## Findings

### F1: The missing general control is independent of model answers

The employee adapter creates privacy text and input controls but no route to
the law viewer. The shared widget adds a document button only for a parsed
provision identifier. This explains the missing control in the supplied replies.

* Questions: Q1, Q2.
* Evidence state: evidence-backed finding.
* Evidence: C1, C2.
* Confidence: high for source behavior; the live transcript is owner-supplied.
  The current shared browser has no open chat, so it was not re-asked.

### F2: The source-status notice is deliberately not a document

reference/status fails the reader's versioned provision format by design.
Relaxing that validation would request a nonexistent saved document and would
misrepresent the answer's evidence. Keep it unchanged.

* Questions: Q2.
* Evidence state: evidence-backed finding.
* Evidence: C2.
* Confidence: high, reader contract and existing tests agree.

### F3: The existing law viewer is a separate read-only page

/law.html lists stored sources, supports searching provisions and displays
saved text with limitations. A normal new-tab link can preserve the conversation
and draft. The server continues to enforce law API permissions.

* Questions: Q1, Q3.
* Evidence state: evidence-backed finding.
* Evidence: C3, C4.
* Confidence: high for existing route and tests; no new API is needed.

## Recommendation and Alternatives

Select a persistent "Open references" link styled with existing button tokens,
outside the reply log and collapsed source details. Open /law.html in a new tab
and announce that in its accessible name. Keep per-provision reader buttons.

| Option | Disposition | Reason |
| --- | --- | --- |
| Persistent viewer link | Selected | Works before a reply and when sources are absent or status-only |
| Treat reference/status as a provision | Rejected | Not a document; violates C2 |
| Require model citations before showing viewer access | Rejected | Repeats the reported dependency |
| Build a new reference browser inside chat | Rejected | Existing viewer already supplies the requested access |

## Scope and Questions

* Goal: restore a visible, working route from employee chat to stored references.
* Audience: staff using the synthetic case demonstrator.
* In scope: employee chat, shared reference reader, focused regression coverage.
* Out of scope: retrieval relevance, model answer quality, legal applicability,
  deployment, private datasets and changes to access rights.
* Criteria: accessible reference access, including replies with no provision
  citation; preserve full citation text, source identity and human review.

| ID | Question | Source | Status |
| --- | --- | --- | --- |
| Q1 | What controls reference access in employee chat? | User report | Answered, F1/F3 |
| Q2 | What happens when only reference/status is cited? | Supplied transcript | Answered, F2 |
| Q3 | Which existing tests exercise the reader and chat? | Validation requirement | Answered, C4 |

## Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Evidence |
| --- | --- | --- | --- | --- |
| D1 | End-to-end automatic work | Confirmed | User | Intake form |
| D2 | Continue current branch, preserve existing untracked file | Confirmed | User | Intake form |
| D3 | Focused research posture | Confirmed | Agent | Bounded UI regression with transcript |
| D4 | Reuse read-only viewer; keep citation validation | Confirmed | Agent | F1-F3 |

## Risks and Open Questions

The supplied page is now on the case list with no open chat. Do not send a model
question just to inspect controls or fabricate a cited provision. Retrieving
better legal context is a separate issue and is not solved by adding navigation.
The existing branch gained another session's renewal-evidence commit during
research; no overlapping source change was observed.

## Planning Readiness and Next Step

| Field | Record |
| --- | --- |
| Research disposition | executed, complete |
| Decision participation | agent-owned, automatic, intake selection |
| Planning Readiness | Ready, F1-F3 support a bounded link and regression change |
| Research depth and helpers | Wider, Deeper and Contrarian completed directly |
| Blockers | None for local investigation |
| Output mode and planning support | convergence; planning after synthesis |
| Continuation owner | Automatic RPI Agent |
| Required gates | Focused local validation and exact-head independent review; remote publication requires owner approval |
| Next action | Automatic transition to Plan; no user decision pending |
| Primary evidence file | .copilot-tracking/research/2026-12-08/chat-law-references-research.md; date from user-supplied clock |

## Research Record

### Method and Boundaries

Focused posture follows the supplied transcript and bounded UI request.
Evidence root is .copilot-tracking/research/2026-12-08.
Candidate areas: chat.js, chat-widget.js, grounding reader, related tests.
Prior-knowledge gate: read specification, addendum, knowledge-base index and
owner context; recent session summary search did not identify this UI regression.
Research is read-only except this artifact and session state. No fixed deadline.

### Extensions and Participation

| Extension | Disposition | Scope |
| --- | --- | --- |
| Repository instructions | Selected | Branch, evidence, validation and UI conventions |
| web-design-guidelines | Selected | Current source fetched 2026-12-08; accessible controls |
| Public-page design skills | Skipped | This is an application control, not a redesign |
| Legal sources | Skipped | No legal interpretation or rule change |

No material intake choice remains unresolved after the form response.

### Research Cycle Log

#### Cycle 1

##### Wider

The chat response mapping and the user's transcript identify shared citation
rendering and the LawStore reader as the relevant boundaries. Reflection:
investigate the citation-identifier contract before changing visibility.

##### Deeper

Read chat widget message rendering, the reader identifier contract, law viewer
and server route, and Node/browser harnesses. Reflection: this is absent
navigation, not a missing script or malformed valid provision.

##### Contrarian

Challenged changing source parsing and conditional source-only controls.
reference/status is intentionally rejected by test_grounding_reader.py.
The law viewer route has independent static/browser coverage and API permission
checks. Reflection: reuse navigation, preserve strict document references.

##### Synthesis and Re-entry

Accepted F1-F3. Rejected status-as-document and a new modal browser. No further
research cycle is needed: the contract, route, alternatives and test seams are
known, and broader model retrieval is outside this UI request.

### Evidence Log

| ID | Claim or finding | Source or location |
| --- | --- | --- |
| C1 | Employee chat maps citations to GroundingReader.referenceId | src/api/src/zava_forward/api/web/chat.js, open |
| C2 | Only versioned provision IDs open the reader; reference/status returns null | src/api/src/zava_forward/api/web/grounding-reader.js, referenceId/button; src/api/tests/test_grounding_reader.py, test_only_provision_references_open_the_reader |
| C3 | Existing read-only viewer and law API permission check | src/api/src/zava_forward/api/web/law.js, list/open/text; src/api/src/zava_forward/api/web/law.html; src/api/src/zava_forward/api/server.py, law GET dispatch |
| C4 | Existing Node and Chromium harnesses execute shipped chat files | src/api/tests/test_chat_widget_focus.py, HARNESS; src/api/tests/test_assistant_panel_a11y_159.py, AssistantPanelBrowserA11y159Tests; src/api/tests/test_epic149_landmarks_skip_link_focus_order.py, ROUTES |
| W1 | Actions need native controls and visible focus | https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md, retrieved 2026-12-08 |

### Artifact self-check

All questions answered; alternatives, limits, three-wave reflection and agent
decisions recorded. No helper ran. No legal claim or operational acceptance.
