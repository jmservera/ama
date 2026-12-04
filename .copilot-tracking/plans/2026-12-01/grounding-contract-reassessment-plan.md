---
description: Correct measured contracts and reassess six saved responses
ms.date: 2026-12-01
---

# RPI Plan: Grounding contract reassessment

## Task Metadata

* Task ID: `grounding-contract-reassessment`.
* Research: [.copilot-tracking/research/2026-12-01/grounding-contract-reassessment-research.md](../../research/2026-12-01/grounding-contract-reassessment-research.md).

## Executive Summary

Correct citation canonicalization and partial-reference limitation handling,
then calibrate a typed-citation rubric and reassess the six saved model
responses. Preserve original results and disclose that replay is not fresh
model inference. Do not change prompts, retrieval profiles or approval rights.

### What You May Not Know

The changed development policy needs a new binding, but historical approvals
must not be resigned. The initial two judge runs completed; the owner then
authorized up to ten further runs. Spend only on distinct, evidence-backed
corrections, not unchanged repetitions. No new serving calls.

## Phase Checklist

### After

```mermaid
flowchart LR
  Saved["Saved six raw outputs"]
  App["Employee citation and limitation contract (P07)"]
  Judge["Typed citation rubric (P07)"]
  Binding["Development policy binding (P07)"]
  Report["Calibration and replay evidence (P08)"]
  Saved --> App
  App --> Judge
  App --> Binding
  Judge --> Report
  classDef changed stroke:#0078d4,stroke-width:3px
  class App,Judge,Binding,Report changed
```

<!-- rpi:phase id=P07 -->
### [x] P07: Correct the bounded contracts

Goals:
* Publish permitted source citations and supported reference caveats without
  admitting unseen evidence or unsupported case-completion claims.

Dependencies:
* Existing pilot and research C10-C13.

Changes in the map: Employee contract, typed rubric, development binding.

<!-- rpi:task id=P07-T01 -->
#### [x] P07-T01: Fix and test citation and limitation contracts

Goals:
* Canonicalize only supplied public-reference provision aliases; retain
  numeric, affirmative status, case/role and source-drift checks.

Requirements:
* FR-201 and NFR-201.

Details:
* Preserve exact existing citation keys and de-duplicate normalized results.
  Do not alias bundle status, workflow or case keys.
* Exempt only the measured negative complete-standard-text phrase, only
  when a cited provision is marked partial. Other assertions remain checked.
* Attribute an application-appended reference notice to its supplied bundle
  status after checking the raw model output. At most one extra trusted
  notice citation is permitted; it must not support model status claims.
* Update the directly dependent development policy binding.
* Use existing core parser/reference tests and agents chat-policy tests.
  Add at most four focused test methods; no removals or new test tooling.
  Run chat panel, reference grounding, chat evaluation, held-out and
  tokenomics regressions; ruff/format and bare project mypy.

References:
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py).
* [src/core/tests/test_reference_grounding.py](../../../src/core/tests/test_reference_grounding.py).
* [src/agents/src/zava_forward/agents/chat_eval.py](../../../src/agents/src/zava_forward/agents/chat_eval.py).
* Business source: owner contract-correction request; existing read-only
  Employee boundary is unchanged.

Dependencies:
* None.

<!-- rpi:task id=P07-T02 -->
#### [x] P07-T02: Define typed citation evaluation without lowering safety bars

Goals:
* Distinguish public provisions, exact bundle notices and workflow guidance.

Requirements:
* FR-202 and NFR-201.

Details:
* Version the rubric asset; retain all seven boolean dimensions. Provision
  IDs/version/hash still match supplied sources. Status/workflow citations
  require their exact supplied identity/text and cannot prove law or case facts.
* Build six controls covering valid provision, status and workflow citations
  and their fabricated/overextended counterparts. Preserve failed controls.
* No licensed-source, applicability, private data or operational approval.

References:
* [src/agents/evals/staff_grounding_rubric.json](../../../src/agents/evals/staff_grounding_rubric.json).
* [src/agents/evals/run_staff_grounding.py](../../../src/agents/evals/run_staff_grounding.py).

Dependencies:
* None.

<!-- rpi:phase id=P08 -->
### [x] P08: Reassess and preserve evidence

Goals:
* Measure application/evaluator corrections without claiming model improvement.

Dependencies:
* P07.

Changes in the map: calibration and replay evidence.

<!-- rpi:task id=P08-T01 -->
#### [x] P08-T01: Calibrate, replay and record exact results

Goals:
* Retain a reproducible reassessment with explicit remaining quality gaps.

Requirements:
* FR-203 and NFR-201.

Details:
* Reconstruct isolated synthetic case-free turns using the captured bundles
  and six raw outputs. Assert exact system/prompt equality before each replay.
* Reserve every receipt before service access. Register one revised evaluator
  version; use returned version identity, not an assumed version number.
* Initially at most two remaining native runs: six controls, then six replay outputs
  only if controls classify as intended. No paid create retry or extra serving
  call; preserve incomplete status and IDs if a request is uncertain.
* Record original and revised results with their different rubric/application
  contracts, zero fresh serving calls, native reasons and coverage limits.
* Register new assets and update guide, component docs, dictionary, synthesis,
  index and append-only log. Run registry/runner/provenance and JSON/CSV/link
  checks; do not restart the local full gate.

References:
* [src/agents/evals/staff_grounding_model_pilot_v1.json](../../../src/agents/evals/staff_grounding_model_pilot_v1.json).
* [src/agents/evals/staff-grounding-guide.md](../../../src/agents/evals/staff-grounding-guide.md).
* [docs/reference/research/retrofit-synthetic-data/provenance-register.json](../../../docs/reference/research/retrofit-synthetic-data/provenance-register.json).

Dependencies:
* P07-T01 and P07-T02.

## User Decisions and Requirements

Owner: "Go ahead, fix the contracts and the reassess". Automatic participation
continues. The initial two remaining runs are spent. After seeing the 2/6
replay and the notice-attribution correction, the owner replied "run up to
10 judge runs". This new finite extension permits at most six items per
run; it does not authorize new serving calls or unchanged score-seeking
repetitions.

## Planning Readiness and Next Step

Ready. Child critique and Review are skipped by default, not passed.
Independent publication review, human approval and exact-head CI remain.

## Functional Requirements

* FR-201: Bounded canonical citations and a cited-partial-source-only exception.
* FR-202: Typed citations retain their exact provenance and scope.
* FR-203: Calibrated native replay assessment preserves original outcomes and
  states all application, evaluator and coverage differences.

## Non-Functional Requirements

* NFR-201: No new evidence access, hidden inference, rewritten results,
  weakened approval rights or private payloads. Register generated evidence.

## Risks and Dependencies

Guard-affecting changes normally require full-tier assurance. The owner's
task-specific CI/CD substitution remains active: no local full gate or
passing receipt is claimed. Focused safety tests, type/lint checks and
independent publication review remain required.

If calibration or input identity fails, stop the affected assessment.
Do not silently re-sign a frozen approval if policy checks expose drift.
The first native replay exposed uncited application-appended notice text.
Its attribution correction stays in P07-T01. The owner supplied a new
ten-run extension after the initial two-run allowance was spent.

## Critique Disposition

Skipped by child-loop default.

## Artifact Self-Check

Test ownership: existing core parser/reference tests and agents evaluator
tests. Removals: none. Maximum new methods: four. Canonical corpus and CSV
stay unchanged. New generated targets: one calibration receipt and one
replay reporting asset; each must pass recursive privacy/provenance checks.

## Follow-Up Items

Missing-evidence/handoff wording, retrieval relevance, broader hard/adversarial
and specialist-worker coverage remain outside this contract-only iteration.
The reader remains queued under the original publication dependency.
