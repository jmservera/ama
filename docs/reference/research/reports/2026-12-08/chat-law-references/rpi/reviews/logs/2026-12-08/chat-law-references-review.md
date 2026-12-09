<!-- markdownlint-disable-file -->
---
description: Local review of persistent employee-chat law reference navigation
ms.date: 2026-12-08
---

# Review: Chat law references

## Executive Summary

Persistent reference navigation meets the local plan. It opens the existing
viewer in a separate tab and does not rely on a reply citing a provision.
Review execution is Complete; the assessed local outcome is Conformant.
The 81-test pass, lint, formatting and API type checks support this bounded
assessment. It is not independent exact-head, hosted CI or deployed proof.

## What You May Not Know

The general viewer link does not establish that a reply cited a provision.
Specific cited-document controls keep their existing validation.

## Findings and Proposed Routes

No substantive finding was identified within P01/P01-T01.

## Parent Decision Record

### Current Disposition

* Based on events: RD-001 through RD-005.
* Participation: agent-owned; walkthrough skipped-auto.
* Review execution: Complete.
* Final outcome: Conformant for the local navigation change.
* Finding decisions: none.
* Next action: preserve the evidence and commit the owner-reviewed change.
* Decisions still needed: explicit push permission before remote publication.

### Decision History

| Event | Subject | Decision source | Status or value | Rationale |
| --- | --- | --- | --- | --- |
| RD-001 | Participation | User intake and automatic session | agent-owned | User selected end-to-end; resumed after pre-commit review with good, go ahead |
| RD-002 | Walkthrough | Agent | skipped-auto | No findings or material decision gap |
| RD-003 | Execution | Agent | Complete | All four files, local requirements, tests and critique compared |
| RD-004 | Outcome | Agent | Conformant, local scope only | Requirements have source and focused runtime evidence; independent and remote gates unclaimed |
| RD-005 | Continuation | User commit approval and agent | accepted | Preserve original evidence and commit; no push, merge or deployment without authority |

## Validation Evidence

| Check | Status | Summary |
| --- | --- | --- |
| Regression against unchanged UI | Failed, expected | No persistent control before fix |
| Initial checks | Failed, corrected | Programmatic focus fixture, line length and dictionary typing; original outcomes retained |
| Focused suite | Passed | 81 tests, including three Chromium tests, no skips |
| Syntax, ruff, format, whitespace | Passed | Shipped chat JavaScript and both edited Python tests |
| API mypy | Passed | 399 files |
| Owner pre-commit review | Approved | Paused as requested; owner replied good, go ahead |
| Independent exact-head review | Not run | Direct review only; do not treat as independent |
| Hosted CI and live deployment | Not run | No remote publication or deployment in this work |

## Risks, Blockers, and Residual Work

No local implementation blocker. Push permission, independent exact-head review,
hosted checks and any deployment proof remain separate requirements. Better law
retrieval remains optional, distinct work owned by the staff-grounding workstream.

## Review Record

### Scope and Evidence

* Task ID: chat-law-references.
* Review date: 2026-12-08.
* Review scope: full local P01/P01-T01 implementation.
* Review depth: standard, default.
* Candidate identity: four worktree files based on 1ee1b79ce.
* Review execution: Complete.
* Helper use: none; bounded evidence is reviewed directly.
* Plan: .copilot-tracking/plans/2026-12-08/chat-law-references-plan.md.
* Critique: .copilot-tracking/reviews/plans/2026-12-08/chat-law-references-plan-critique.md.
* Changes: .copilot-tracking/changes/2026-12-08/chat-law-references-changes.md.
* Research: .copilot-tracking/research/2026-12-08/chat-law-references-research.md.

### Opening Review State

Assess persistent visibility, ordinary native navigation, no loss of draft or
conversation, preserved citation parsing, keyboard order, focused checks and
documented limits. Only this record may change during Review.
The parent owns outcomes and routes; source and plan remain read-only.
The user approved the pre-commit review; no push or deployment is inferred.

### Acceptance and Change Coverage

| Requirement or scope | Implementation and validation evidence | Assessment |
| --- | --- | --- |
| FR-001 | chat.js open creates the link before loading admission; Node regression covers empty/status-only/case-only sources and both storage states | Met |
| FR-002 | Fixed href, native new-tab anchor and noopener/noreferrer; Chromium opens actual law.html and reads fixture-backed source/provision text while retaining draft/page/chat | Met |
| NFR-001 | Native keyboard activation, new-tab accessible name and inherited focus; Chromium tests 1280x900 and 390x844 bounds and target size; existing keyboard sequence updated | Met |
| NFR-002 | 81 passing focused tests, reader/baseline/content tests, ruff, format and API mypy; only four planned files changed | Met for local scope |
| P01/P01-T01 | Checked task and completed-work entry agree with the diff and README | Met |
| Citation identity and source limits | Reader parser and per-source controls unchanged; no fabricated status-document link; existing privacy and applicability text retained | Met |
| User pause and resume | No commit while paused; owner explicitly resumed before commit | Met |
| Business context | Task Requirements cite local FR/NFR IDs; referenced upstream plain-language and keyboard context is unchanged, with no Business Alignment divergence | No source update needed |

### Critique and Follow-Up Assessment

Critique completed with Pass and no findings. No material implementation-time
design change was reported. The corrected test focus models actual keyboard
navigation rather than weakening the visible-focus requirement.

| Follow-up | Boundary and route |
| --- | --- |
| Better Awaab's Law answers | Outside navigation; distinct retrieval/answer-quality work, not a local defect |

### Web Interface Guidelines

Source refreshed 2026-12-08 before review. Existing project sentence case and
ASCII content rules take precedence over generic title-case typography advice.

src/api/src/zava_forward/api/web/chat.js:157 - pass; native navigation, accessible new-tab name, no lost draft, unchanged disclosure and privacy behavior.

### Reviewer Self-Check

All local requirements, markers, critique, changed files, validation results,
pause/resume direction and follow-up boundaries were compared in one direct
pass. No helper ran and no source, plan or changes record changed during this
review. No validation was executed by the review phase. Missing evidence is
limited to independent/hosted/live acceptance, which is not claimed.
