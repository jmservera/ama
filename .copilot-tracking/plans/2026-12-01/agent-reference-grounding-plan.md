---
description: Bounded staff-agent reference retrieval and grounding evaluation plan
ms.date: 2026-12-01
---

# RPI Plan: Agent reference grounding

## Task Metadata

* Task ID: `agent-reference-grounding`
* Date: 2026-12-01
* Research: [.copilot-tracking/research/2026-12-01/agent-reference-grounding-research.md](../../research/2026-12-01/agent-reference-grounding-research.md)

## Executive Summary

Connect the five staff specialists and Employee assistant to the existing
versioned regulatory corpus. Retrieve a small task-relevant reference set,
preserve source caveats and citation identities, and keep reference statements
separate from case evidence and legal decisions. Add synthetic regression
evaluations and native Foundry boolean rubric definitions with an explicit
opt-in hosted runner.

Planning is complete. Standard critique returned two Medium findings; both are
addressed in the task conditions below and require regression evidence.
No collector repair is planned: the diagnostic found no instrumented gap-check
invocation and current ingestion works.

### What You May Not Know

Seeded law sources are reference copies, not reviewed operational rules. The
corpus includes incomplete material and records licensed PAS 2035 text as missing.
Hosted judge compatibility and paid inference are validation gates.

## Phase Checklist

### Before

```mermaid
flowchart LR
    subgraph core["core"]
        L["LawStore"]
        S["Staff prompts: case evidence only; changed P01"]
    end
    subgraph api["api"]
        A["Composition; changed P01"]
    end
    A -->|creates| S
    A -->|opens| L
    classDef changed stroke-width:3px
    class S,A changed
```

### After

```mermaid
flowchart LR
    subgraph core["core"]
        L["LawStore"]
        G["Bounded reference adapter; new P01"]
        S["Staff prompts: cited references plus case evidence; changed P01"]
    end
    subgraph api["api"]
        A["Composition injects reference adapter; changed P01"]
    end
    subgraph agents["agents"]
        E["Synthetic grounding evaluations and Foundry rubric runner; new P02"]
    end
    A -->|injects| G
    A -->|creates| S
    G -->|retrieves| L
    S -->|requests references| G
    E -.->|exercises| S
    E -.->|checks| G
    classDef changed stroke-width:3px
    classDef new stroke-dasharray:6 4,stroke-width:2px
    class S,A changed
    class G,E new
```

<!-- rpi:phase id=P01 -->
### [x] P01: Ground staff prompts in versioned references

Goals:
* Staff generation receives bounded, attributable reference context without new
  legal authority or access to private knowledge-base material.

Dependencies:
* Research complete and evaluation scope confirmed.

Changes in the map: reference adapter, staff prompts and API composition.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Add bounded retrieval and source controls

Goals:
* Return task-relevant, current-version provisions or explicit source gaps.

Requirements:
* FR-001, FR-002, NFR-001, NFR-002.

Details:
* Use the existing LawStore API and register. Exclude historical, consultation,
  future, unparseable and unknown sources from answer context; preserve unreviewed
  and partial reference caveats without calling them operational authority.
* Bound query length, candidate count, excerpt count and serialized context.
  Keep complete metadata and explicit truncation or exclusion notices.
* Apply capability source scope inside LawStore search before top-k limiting;
  otherwise long unrelated sources can starve the assessment profile. Preserve
  unscoped search behaviour and test every profile against the public corpus.
* Retrieval failures propagate explicitly; missing configuration produces a
  visible reference-unavailable notice rather than a claimed grounded answer.
* Own focused adapter tests in core; at most 12 new test methods.

References:
* [src/core/src/zava_forward/core/lawstore.py](../../../src/core/src/zava_forward/core/lawstore.py): versioned retrieval.
* [docs/reference/regulatory/README.md](../../../docs/reference/regulatory/README.md): source authority and gaps.

Dependencies:
* None.

<!-- rpi:task id=P01-T02 -->
#### [x] P01-T02: Integrate specialists and Employee chat

Goals:
* Both generation paths receive reference citations and enforce their boundaries.

Requirements:
* FR-001, FR-002, FR-003, NFR-001, NFR-002.

Details:
* Capture references in specialist snapshots and signatures; worker and API use
  the same captured bytes. Update prompt and registry binding as needed.
* Inject the adapter in API composition. Chat retrieves after access/refusal
  checks, adds reference citations and rechecks them before publication.
* Keep stored-case access, release/consent checks, rules-first answers, no-model
  paths and resident assistance unchanged. Reference absence is explicit.
* Append a deterministic reference-only/human-review notice when an answer cites
  references; expose source metadata and never use a reference to establish a
  case fact or approval. Recompute chat references before publication and test
  a mid-call source-version change; specialist source signatures cover references.
* Own focused composition tests in existing/core tests; at most 8 new methods.
  Run dispatch, chat routing/panel, task-contract and assistant regression suites.
* Keep the directly dependent citation caption distinct from case records in
  the existing chat UI. No styling or interaction change; run the existing
  Node rendering check plus accessibility/content guards for this one-line fix.

References:
* [src/core/src/zava_forward/core/assistants.py](../../../src/core/src/zava_forward/core/assistants.py): snapshots and prompt binding.
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py): isolated source/citation checks.
* [src/api/src/zava_forward/api/server.py](../../../src/api/src/zava_forward/api/server.py): dependency composition.
* [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md): FR-055/058 and AC-104; unsigned proposal, not operational approval.
* [docs/brds/agentic-retrofit-programme-brd.md](../../../docs/brds/agentic-retrofit-programme-brd.md): FR-043 and RULE-022; unsigned proposal.

Dependencies:
* P01-T01.

<!-- rpi:phase id=P02 -->
### [x] P02: Evaluate grounding and preserve delivery evidence

Goals:
* Detect grounding regressions independently from fluent output and make the
  hosted evaluation path reproducible.

Dependencies:
* P01.

Changes in the map: synthetic evaluations and Foundry rubric runner.

<!-- rpi:task id=P02-T01 -->
#### [x] P02-T01: Add synthetic fixtures and rubric tooling

Goals:
* Exercise all confirmed staff populations and demonstrate retrieval,
  abstention, source-status handling and citation validation.

Requirements:
* FR-004, FR-005, NFR-001, NFR-003.

Details:
* Canonical targets: agents eval JSON dataset and boolean rubric definition.
  Generated CSV is derived from JSON, never independently edited.
* At least 30 pairs; proposed counts easy 6, grounding 9, hard 6, negative 6,
  safety 3. Record overlapping population counts and AI-generated provenance.
* Review 5-8 representative cases with the owner before finalizing the dataset.
* Deterministic evaluations must exercise actual retrieval/composition, not
  hardcoded desired answers. Scripted responses remain labelled scripted.
* Native Foundry rubric runner registers immutable versions and can submit
  actual supplied candidate responses with source context. Offline success is
  never reported as hosted success or generative quality acceptance.
* At most 8 focused new agents test methods. No test removals.

References:
* [src/agents/evals](../../../src/agents/evals): existing evaluation home.
* [src/agents/tests/test_regulatory_answers.py](../../../src/agents/tests/test_regulatory_answers.py): existing synthetic evaluation pattern.
* Microsoft Learn quality-rubric page, checked 2026-12-01; W2 in research.

Dependencies:
* P01-T02.

<!-- rpi:task id=P02-T02 -->
#### [x] P02-T02: Validate and document the result

Goals:
* Preserve exact commands, outcomes, trace diagnosis and remaining acceptance
  gates without claiming unrun hosted or live checks.

Requirements:
* FR-004, FR-005, NFR-003.

Details:
* Run focused unittest selectors, ruff, format and bare mypy in modified projects.
* Record the full-tier classification: cross-cutting source grounding and prompt
  safety. Independent exact-head review and full external receipt precede any
  publication; missing prerequisites block publication, not evidence retention.
* Update component READMEs and knowledge-base index/log for the durable trace and
  grounding findings. No immutable regulatory snapshot edits.
* A live smoke may use one eligible synthetic document only after its bounded
  external action is authorized. No Azure configuration mutation is planned.

References:
* [src/README.md](../../../src/README.md): local RPI gate.
* [docs/reference/method/tracking-retention-policy.md](../../../docs/reference/method/tracking-retention-policy.md): original evidence retention.

Dependencies:
* P02-T01.

## User Decisions and Requirements

* End-to-end automatic mode confirmed; ordinary decisions are agent-owned.
* Staff scope and five staff populations confirmed in the evaluation form.
* Use public sources, preserve human decisions, leave resident answers unchanged.
* Prefer Foundry rubric evaluation; do not invent judge support or results.
* No automatic push. Shared-system actions and paid runs retain explicit gates.

## Planning Readiness and Next Step

Ready for implementation. Standard critique is complete and its two Medium
findings are addressed by explicit task conditions. Hosted validation may remain blocked on
judge compatibility and finite cost authority without blocking local work.

## Functional Requirements

* FR-001: Five specialists and Employee chat load bounded task-relevant
  references from LawStore rather than model memory or raw knowledge-base files.
* FR-002: Preserve citation/version/hash/status/authority/date/completeness and
  reference-only caveats; disclose missing or excluded sources.
* FR-003: Preserve case permissions, consent, release, signature and output checks.
* FR-004: At least 30 synthetic evaluation pairs plus focused tests detect
  retrieval, grounding, citation, status, failure and injection regressions.
* FR-005: Supply native Foundry rubric definitions and a reproducible opt-in
  execution path; distinguish hosted, deterministic and not-run results.

## Non-Functional Requirements

* NFR-001: No private material, real resident data, licensed standard text,
  source fetching over the network at request time or new legal authority.
* NFR-002: Bounded deterministic context and immutable captured specialist
  reference content; changes invalidate affected source signatures/releases.
* NFR-003: Focused development checks, full pre-publication gate, independent
  review and explicit unperformed-check reporting.

## Risks and Open Questions

* P02-T01: the deployed judge completed the authorized calibration, but its
  ongoing support is not established by the published model table. Recheck
  platform contracts before future opt-in judging.
* P02-T02: a full gate may expose unavailable prerequisites; preserve the blocker.
* P01-T02: reference citations must not be discarded by specialist filters or
  mistaken for case facts; test both composition and output handling.

## Dependencies

Existing LawStore seed and deployed SQL/blob configuration; no schema or
infrastructure change. Missing sources remain missing.

## Critique Disposition

* Setting: standard, first-task default.
* Status: Complete; original verdict Revise, no Critical or High findings.
* PC-001: addressed in P01-T02 by mandatory visible reference notice and tests.
* PC-002: addressed in P01-T02 by completion-time reference comparison and test.
* Original critique is retained without rewriting its verdict.

## Artifact Self-Check

Task ownership, additions cap, zero removals, canonical/generated targets and
semantic-versus-regression checks are explicit. Source caveats and hosted gates
remain separate from implementation readiness.

## Follow-Up Items

None selected outside the request.

## Handoff

Changes record:
`.copilot-tracking/changes/2026-12-01/agent-reference-grounding-changes.md`.
