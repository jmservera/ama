<!-- markdownlint-disable-file -->
---
description: Restore persistent employee-chat access to the existing law viewer
ms.date: 2026-12-08
---

# RPI Plan: Chat law references

## Task Metadata

Navigation copy: repository links are rebased for this location. The
[unchanged original](chat-law-references-plan.original.txt) retains its original
bytes and path context; the preservation manifest records both hashes.

* Task ID and slug: `chat-law-references`
* Date: 2026-12-08

## Executive Summary

Add a persistent "Open references" control to employee chat. It opens the
existing read-only law viewer in a new tab, leaving the conversation and draft
in place. Preserve the separate controls for genuinely cited documents.
The bounded plan is ready after its standard critique, with no findings.

### What You May Not Know

A reference availability notice is not a provision. Changing that notice into
a document link would be incorrect; this fix supplies general navigation.

## Phase Checklist

### After

```mermaid
flowchart LR
    accTitle: Employee chat opens stored references
    accDescr: A persistent chat link opens the existing law viewer in another tab.
    subgraph chat["Employee chat"]
        entry["Open references; preserves draft (changed P01)"]
    end
    subgraph law["Existing law store"]
        viewer["Read-only viewer"]
    end
    entry -->|opens in new tab| viewer
    classDef changed stroke-width:3px
    class entry changed
```

<!-- rpi:phase id=P01 -->
### [x] P01: Restore persistent reference access

Goals:
* Staff can browse stored references without depending on an answer's citations.

Dependencies:
* Completed research F1-F3; current branch reuse confirmed by owner.

Changes in the map: changes the employee chat entry area to open the existing viewer.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Add reference navigation and regression coverage

Goals:
* A visible control opens the law viewer while retaining the user's chat.

Requirements:
* `FR-001`, `FR-002`, `NFR-001`, `NFR-002`.

Details:
* Use a native link with existing `btn alt` styling, fixed `/law.html` href,
  `_blank` target, `noopener noreferrer`, and a new-tab accessible name.
  Place it outside collapsed disclosures and the reply log.
* Test ownership: extend existing `test_chat_widget_focus.py` with at most one
  state-matrix Node test; extend `test_assistant_panel_a11y_159.py` with at most
  one Chromium test. Update existing keyboard sequences for the added stop.
  No removed tests, no new test file, no generated source targets.
* Check blank, status-only and case-only replies, and both stored and unstored
  admission. Chromium must activate the native link with Enter, verify a
  separate viewer tab and search controls, retain the draft and original page,
  and measure visibility at desktop and narrow widths. No paid inference.
* Update related API README. Run Node syntax, focused widget/reader/a11y,
  accessibility-baseline/content-standard tests, ruff and bare API mypy.
* Focused tier: navigation-only UI; no permissions, dependencies, gate,
  infrastructure, SQL or deployment changes. Hosted CI and live deployment
  verification remain pending unless separately authorized.

References:
* [src/api/src/zava_forward/api/web/chat.js](../../../../../../../../../src/api/src/zava_forward/api/web/chat.js): employee adapter.
* [src/api/src/zava_forward/api/web/law.html](../../../../../../../../../src/api/src/zava_forward/api/web/law.html): viewer destination.
* [src/api/tests/test_chat_widget_focus.py](../../../../../../../../../src/api/tests/test_chat_widget_focus.py): Node harness.
* [src/api/tests/test_assistant_panel_a11y_159.py](../../../../../../../../../src/api/tests/test_assistant_panel_a11y_159.py): Chromium harness.
* [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../../../../../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md): SA-003/004/009 and AC-034; draft, not formal acceptance.
* [docs/reference/research/ux/content-standard.md](../../../../../../../../../docs/reference/research/ux/content-standard.md): existing plain-language and unapproved-source limits.
* [docs/brds/agentic-retrofit-programme-brd.md](../../../../../../../../../docs/brds/agentic-retrofit-programme-brd.md): NFR-008 as cited by the WCAG baseline; unsigned upstream context, no authority change.
* [.copilot-tracking/research/2026-12-08/chat-law-references-research.md](../../research/2026-12-08/chat-law-references-research.md): F1-F3.

Dependencies:
* None beyond phase prerequisites.

## User Decisions and Requirements

### Confirmed User Direction

* Restore the missing control for law-store references.
* Work end to end on the current branch; preserve other work.

### Planning Decisions and Feedback

| Group | Decision or feedback item | Status | Owner | Basis |
| --- | --- | --- | --- | --- |
| D4 | Reuse read-only viewer in a new tab | Confirmed | Agent | Research F1-F3; preserve draft |
| D5 | Focused tier | Confirmed | Agent | Navigation-only change, no security semantics |

No material user decision remains unresolved. No new ADR is warranted for a
link to an existing viewer; no system boundary or authority changes.

## Planning Readiness and Next Step

| Field | Record |
| --- | --- |
| Planning execution and readiness | Complete; Ready after standard critique Pass |
| Decision participation | agent-owned, user-selected automatic mode |
| Blockers | None for local implementation; publication remains separately gated |
| Latest critique | [.copilot-tracking/reviews/plans/2026-12-08/chat-law-references-plan-critique.md](../../reviews/plans/2026-12-08/chat-law-references-plan-critique.md), Complete / Pass, no findings |
| Next action | Implementation and local Review completed; preserve evidence and commit after owner approval |
| Changes record | `.copilot-tracking/changes/2026-12-08/chat-law-references-changes.md` |

## Functional Requirements

* `FR-001`: Visible reference navigation exists before any answer and persists
  for empty, case-only and status-only citations, stored or unstored.
* `FR-002`: It opens `/law.html` in a new tab without clearing or closing chat,
  changing a record, fabricating a provision or bypassing existing access.

## Non-Functional Requirements

* `NFR-001`: Native keyboard navigation, meaningful accessible name, existing
  focus styling and narrow-width visibility; retain source notices and text.
* `NFR-002`: Focused regressions pass; unrelated files remain untouched.
  Independent exact-head review and remote/human gates remain distinct.

## Risks and Open Questions

| Item | Affected task | Treatment |
| --- | --- | --- |
| Added keyboard stop changes existing assertions | P01-T01 | Update only affected sequences |
| Viewer unavailable or denied | P01-T01 | Existing viewer and server errors remain authoritative |
| Concurrent branch commits | P01-T01 | Check exact head before staging; stage only owned paths |
| Missing prose detector | P01-T01 | No installed detector found; follow writing rules, disclose if asked |

## Dependencies

Existing Node and Playwright harnesses. Install nothing unless validation
reports a missing prerequisite.

## Sources

Research C1-C4 and W1; repository guidance; owner intake and transcript.

## Critique Disposition

* Setting: standard, first-task default.
* Execution: Complete.
* Verdict: Pass.
* Findings: none, all four direct lenses completed.

## Artifact Self-Check

One bounded phase, task-local source/test ownership, explicit requirements and
publication limits. No change to model retrieval, approvals or legal duties.

## Follow-Up Items

* Better answers about Awaab's Law are outside this navigation fix.

## Handoff

Automatic parent continues after standard critique. No push or deployment
without separate owner approval.
