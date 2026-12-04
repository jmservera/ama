---
description: Enforce typed reference evidence and measure six bounded Employee answers
ms.date: 2026-12-01
---

# RPI Plan: Grounding Typed Evidence

## Task Metadata

* Task ID and slug: `grounding-typed-evidence`.
* Date: `2026-12-01`, inherited session date.
* Research: [.copilot-tracking/research/2026-12-01/grounding-typed-evidence-research.md](../../research/2026-12-01/grounding-typed-evidence-research.md).

## Executive Summary

Enforce a compact typed response for reference-bearing Employee advisory
turns, reconcile actual visibility/gaps before publication checks, and
validate authored support by section. Preserve legacy/reference-free paths
and the public reply shape. Then measure six new nano outputs with the
original questions/public bundles and unchanged calibrated v3.

### What You May Not Know

The prior published `c92e09dbe` passed all 18 Source projects CI jobs but
still scored 3/6. This separate child has six new serving attempts authorized,
zero spent; eight judge runs remain. Planning is active, with no source edit
or paid call in this child.

## Phase Checklist

### Before

```mermaid
flowchart LR
  subgraph Core["<code>src/core/.../chat_panel.py</code>"]
    Ask["Employee request"]
    Parse["Legacy reply parser"]
    Check["Whole-answer checks"]
  end
  Ask -->|parses reply with| Parse
  Ask -->|checks draft with| Check
```

### After

```mermaid
flowchart LR
  subgraph Core["<code>src/core/.../chat_panel.py</code>"]
    Ask["Conditional Employee request (P11)"]
    Typed["Typed reference reply and actual limits (P11)"]
    Parse["Legacy reply parser"]
    Check["Section support and whole-output checks (P11)"]
  end
  subgraph Evals["<code>src/agents/evals/</code>"]
    Report["Fresh typed-evidence report (P12)"]
  end
  Capture["Bounded capture and reporting (P12)"]
  Judge["Unchanged calibrated native v3"]
  Ask -->|parses reference advisory replies with| Typed
  Ask -->|parses other replies with| Parse
  Ask -->|checks all assembled text with| Check
  Capture -->|captures six attempts through| Ask
  Capture -->|submits six published outputs to| Judge
  Capture -->|writes results to| Report
  classDef changed stroke-width:3px
  classDef new stroke-width:3px,stroke-dasharray:6 4
  class Ask,Check changed
  class Typed,Capture,Report new
```

<!-- rpi:phase id=P11 -->
### [x] P11: Enforce reference evidence responsibility

Goals:
* Reference-bearing Employee advisory replies expose evidence scope and
  missing records, with no unchecked metadata or cross-section support.

Dependencies:
* Research F13-F15, C18-C23 and D17-D20.

Changes in the map: conditional Employee request, typed reply and section checks.

<!-- rpi:task id=P11-T01 -->
#### [x] P11-T01: Implement, bind and test the typed advisory contract

Goals:
* Publish a flat supported answer from validated typed sections and actual
  supplied limits; preserve every non-advisory/reference-free path.

Requirements:
* FR-401, FR-402 and NFR-401.
* PRD-2026-AMA48-001 AC-106 cited-support/doubt-route boundary only
  (`docs/prds/zava-forward-retrofit-programme-demonstrator.md`); this does not
  deliver the whole regulatory-assistant requirement.
* Research F13-F15 and D19-D20.
* The reference-bearing advisory wire shape is contractual:

```json
{
  "answer": "A concise claim scoped to the supplied evidence.",
  "citations": ["a supplied supporting source ID"],
  "basis": "reference",
  "record_scope": "workflow/visibility",
  "reference_scope": "reference/status",
  "handoff": {
    "text": "A suggested human review step supported by its own source.",
    "citations": ["reference/status"]
  }
}
```

* `basis` is one of `reference`, `reference-status`, `workflow` or
  `case`, matching the main answer's supplied citation kind. The exact known
  status ID `reference/status` may normalize to `reference-status`; it is not
  an alias for case or provision evidence. The two scope
  pointers are exact required identities, not invented text.
* Explicit abstention remains `{"answer":"","citations":[]}`.
  Malformed/nonempty legacy responses in the new mode are withheld with a
  content-free contract reason, not silently accepted.

Details:
* Activate only when an explicit advisory skill and a retained reference
  bundle are present. Append conditional instructions, preserving source
  context and legacy/reference-free/omitted-reference input behavior.
* Reuse the current citation alias logic with a strict option or shared
  parsed-object helper; reject unknown, wrong-kind, malformed and excess
  citations rather than dropping them in typed mode. Keep legacy filtering.
* Reconcile record visibility and reference notice/gaps from the actual
  supplied sources before checks. Keep model-authored answer and handoff
  separate from this application metadata.
* Check lexical support per authored section, using only that section's
  citations and the existing partial-source condition. The mandatory notice
  citation must not make an unrelated case assertion appear supported.
  Check all assembled text for isolation, action and regulatory violations
  after role/source rechecks. Preserve fallback/rules behavior and meter shape.
* Keep existing 16,000 input characters, 600 serving output tokens, 8,000
  stored characters and citation caps. Bound raw/section/assembled shapes and
  reject overflow explicitly; no silent truncation. Avoid duplicate notices.
* Include conditional instructions and typed support policy in development
  bindings. Do not edit shared specialist prompts, frozen approvals, source
  snapshots or retrieval profiles.
* Extend existing reference fixtures/production-composition tests and existing
  chat/binding tests. At most four new test methods; use table cases for
  malformed IDs/types/basis, no-case/case scope, main/handoff status-number
  leakage, per-section support and legacy/reference-free preservation.
  Retain source/role drift, overflow and affirmative claim regressions.
* Run focused chat/reference, chat-eval, held-out, tokenomics, runner/registry
  and provenance tests; lint/format and bare project mypy. Preserve the known
  unchanged whole-core baseline if it persists. Update component docs.

References:
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py): request, parser and publication integration.
* [src/core/tests/test_reference_grounding.py](../../../src/core/tests/test_reference_grounding.py): real retrieval and safety fixtures.
* [src/core/tests/test_chat_panel.py](../../../src/core/tests/test_chat_panel.py): legacy parser behavior.
* [src/agents/src/zava_forward/agents/chat_eval.py](../../../src/agents/src/zava_forward/agents/chat_eval.py): development bindings.
* [docs/prds/zava-forward-retrofit-programme-demonstrator.md](../../../docs/prds/zava-forward-retrofit-programme-demonstrator.md): AC-106 boundary.

Dependencies:
* None.

<!-- rpi:phase id=P12 -->
### [ ] P12: Measure the typed application contract

Goals:
* Retain a genuine six-answer comparison under fixed public evidence,
  nano serving model and calibrated v3, without hiding failures or spending
  beyond the new authority.

Dependencies:
* P11.

Changes in the map: bounded capture/reporting and fresh typed-evidence report.

<!-- rpi:task id=P12-T01 -->
#### [ ] P12-T01: Capture, judge and publish the bounded typed comparison

Goals:
* Preserve raw typed outputs, application composition and native findings,
  including any remaining failures and exact finite paid usage.

Requirements:
* FR-403 and NFR-401.
* Research C18, D17 and D18.

Details:
* Use the original six questions, advisory lenses and public bundles,
  including the existing upload quarantine. User/context sources remain
  byte-identical; only conditional system instructions/protocol change.
  Expected answers and native judge reasons must not enter serving inputs.
* First run zero-call preflight for all six. Reserve exclusive receipts and
  count every physical attempt before effect. Use the same `standard` nano
  deployment with no application/SDK retry: at most six new attempts total.
* Preserve response IDs, usage, unmodified raw typed JSON, published outcome,
  original/fresh input hashes, runtime hashes and exact new instructions.
  Distinguish application-rendered limits from model-authored text.
* Submit one run of at most six published outputs using unchanged calibrated
  v3 and judge `gpt-6.2-sol`, from the eight remaining judge runs. Reserve the
  receipt before creates; no blind retry or unchanged score-seeking repeats.
  If a measured contract mismatch has a narrow evidence-backed correction,
  preserve the original result, add negative controls and replay saved outputs
  with identical captured inputs and zero inference. One distinct corrected-
  runtime assessment may use another authorized judge run. Do not repair raw
  model text, generalize negation or relax rubric criteria.
* Generate only a scanned reporting projection at
  `src/agents/evals/staff_grounding_typed_evidence_v1.json`. Keep full source
  payloads in the authorized Foundry run; omit source excerpts, full citation
  text and creator identity from public reporting.
* Register provenance; update the guide, dictionary, synthesis, index and
  append-only log. Preserve every earlier corpus/rubric/control/outcome asset.
  Run existing registry/runner/provenance checks, canonical JSON/CSV
  validation, recursive privacy scans, added links, JSON and whitespace.
* Obtain a bounded independent assessment and exact-commit attestation,
  publish on the existing topic under retained authority and observe
  exact-head hosted CI. Do not merge or restart the owner-stopped full gate.
  A result below six passes is retained with unresolved work, not renamed
  acceptance. Further serving inference needs another explicit allowance.

References:
* [src/agents/evals/staff_grounding_answer_quality_v1.json](../../../src/agents/evals/staff_grounding_answer_quality_v1.json): immutable 3/6 baseline.
* [src/agents/evals/run_staff_grounding.py](../../../src/agents/evals/run_staff_grounding.py): existing native preparation/runner.
* [src/agents/evals/staff-grounding-guide.md](../../../src/agents/evals/staff-grounding-guide.md): history and reporting.

Dependencies:
* P11-T01.

## User Decisions and Requirements

The owner selected "Implement a typed-evidence contract and authorize up to
six new paid serving calls, using the existing judge budget".
Research D17-D20 resolves the scope and ordinary design choices.
Agent-owned automatic participation continues. Reader work remains queued.

## Planning Readiness and Next Step

Ready. Research F13-F15 supports P11/P12 and all material design decisions
are agent-owned and recorded. Child critique and Review are skipped by the
inherited default, not passed. Independent publication assessment remains
required. Proceed to P11-T01 with the existing changes-record convention.

## Goals and Scope

Make evidence responsibility enforceable without new source access or
unchecked answer text. Preserve public sources/model/v3, earlier outcomes,
case/role/privacy rights, legacy behavior and specialist approvals.
No reader, deployment, package addition or operational authority change.

## Risks and Open Questions

Typed fields do not prove semantic entailment. Actual metadata composition
must remain distinguishable from model-authored text. The conditional
instructions and typed policy must enter development bindings, and extra
metadata must not support unrelated case-status claims.

| Priority | Task | Risk or gap | Disposition |
| --- | --- | --- | --- |
| Low | P11-T01 | PRD-2026-AMA48-001 is in-review, not approved; no successor | Use only its existing cited-support boundary; no approval claim or document amendment |
| Medium | P12-T01 | Source kind and typed fields do not prove semantic entailment | Preserve native results, including unsupported provenance; no guaranteed uplift |
| Medium | P11-T01 | Safety-control clarification normally has full-tier impact | Retain owner's specific CI/CD substitution and stopped full local gate; no full receipt claim |

## Functional Requirements

* FR-401: Reference-bearing explicit advisory turns require the typed
  source-kind, scope-pointer and separately cited handoff contract.
* FR-402: Reconcile actual visibility/reference limits before checks; validate
  authored support per section and preserve the flat public reply contract.
* FR-403: Capture at most six genuine new nano attempts and assess published
  outcomes under fixed context and unchanged v3 with honest reporting.

## Non-Functional Requirements

* NFR-401: Preserve role/privacy/source drift, human approval, legacy/rules
  behavior, bounds, meter shape, specialist approvals, immutable history and
  finite paid budgets. No unchecked additions or cross-section support leakage.

## Sources

Research C18-C23 and the explicit owner choice govern this correction.
The quick search found PRD-2026-AMA48-001 AC-106 cited-support/doubt-route
boundaries; its current status is in-review with no successor. This work
does not claim the whole regulatory-assistant requirement or change the PRD.
No task-specific reference-grounding/Employee-chat ADR matched.

Search: `Employee chat`, reference grounding and cited-support headings in
the current PRD/ADR folders. The PRD has no superseding successor. No business
artifact is amended by this implementation.

## Critique Disposition

Skipped by child-loop default; no new critique requested.

## Artifact Self-Check

Canonical targets are the Employee contract, existing tests/bindings and
documentation. Only the new reporting projection is generated. Test removals:
none; maximum new test methods: four. Existing fixture updates preserve their
original safety assertions. Semantic quality remains the native comparison,
not the unit-test pass count. No new dependency or tooling is required.

## Follow-Up Items

* The reference reader remains queued.
* Wider specialist, hard/adversarial and expert acceptance remain separate.

## Handoff

Implementation owns
`.copilot-tracking/changes/2026-12-01/grounding-typed-evidence-changes.md`.
No new serving call is permitted until P11 and all six zero-call preflights
pass; the new allowance is six attempts, zero spent.
