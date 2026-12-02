---
description: Bounded real-model grounding pilot and interpretation
ms.date: 2026-12-01
---

# RPI Plan: Grounding quality evaluation

## Task Metadata

* Task ID and slug: `grounding-quality-eval`
* Plan date: 2026-12-01

## Executive Summary

Measure six actual Employee assistant answers using the existing questions,
public references and unchanged v2 rubric. Separate those outcomes from the
earlier two-control calibration. Both phases are complete: 1/6 passed, five
failed and none errored. Improvement proposals are documented, not implemented.

### What You May Not Know

All six selected questions are easy. Five advisory lenses share the Employee
interface; they are not the separate specialist workers. No full benchmark,
adversarial acceptance or legal approval can follow from this pilot.

## Phase Checklist

This work changes two evidence parts only: the native pilot receipt (P05) and
the evaluation guide/knowledge-base explanation (P06). Runtime connections,
source files, prompts, model routing and rubric criteria are unchanged.

<!-- rpi:phase id=P05 -->
### [x] P05: Obtain real responses and native judge results

Goals:
* Replace absent serving-model evidence with a bounded, reproducible pilot.

Dependencies:
* Owner's six-call permission and the existing three-run judge allowance.

Changes in the map: native pilot receipt.

<!-- rpi:task id=P05-T01 -->
#### [x] P05-T01: Capture and judge six Employee responses

Goals:
* Observe actual answers to SG-001 through SG-006, not scripted substitutes.

Requirements:
* FR-101, FR-102 and NFR-101.

Details:
* Use production `ChatPanel.ask` with a fresh local synthetic, case-free store,
  actual public `LawStore` retrieval, and the five advisory lenses plus general.
* Use the current `standard` deployment and record the actual returned model.
  Reserve and fsync capture evidence before inference; cap attempts at six,
  disable transport retries, preserve raw and published responses.
* Check the exact prepared payload offline. Submit one at-most-six-item run
  using service evaluator version 2 and the previously used judge deployment.
  Reserve service receipts and retain IDs; do not retry an uncertain create.
* Preserve source metadata, coverage, errors and original raw outcomes.
* Apply an additional conservative upload filter before serving inference.
  Offline checks found that escaped public text `\n26th` matches the existing
  postcode pattern. Quarantine that source with an explicit gap rather than
  weaken the checker, modify the source or send flagged text. Record this
  evaluation-only filter as a limitation, not production behavior.

References:
* [src/agents/evals/run_staff_grounding.py](../../../src/agents/evals/run_staff_grounding.py)
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py)
* [src/core/src/zava_forward/core/reference_grounding.py](../../../src/core/src/zava_forward/core/reference_grounding.py)

Dependencies:
* None beyond phase prerequisites.

<!-- rpi:phase id=P06 -->
### [x] P06: Explain results and improvement priorities

Goals:
* Turn per-dimension evidence into bounded, actionable improvements.

Dependencies:
* P05.

Changes in the map: evaluation guide and knowledge-base explanation.

<!-- rpi:task id=P06-T01 -->
#### [x] P06-T01: Record failure analysis and validate evidence

Goals:
* Explain the old 50 percent accurately and identify any actual new weaknesses.

Requirements:
* FR-103 and NFR-101.

Details:
* Report per-item and per-dimension results, actual model identity, reference
  coverage and application withholds separately from judge failures.
* Keep genuine failures; do not weaken thresholds or spend another run
  automatically. Record retrieval, output and evaluator-contract issues
  separately, including useful next experiments if this small pilot passes.
* Update the existing guide and knowledge-base synthesis, index and log.
  Persist reusable synthetic receipt/capture evidence and register any new
  evaluation assets under the existing provenance/registry mechanisms.
* Run affected registry, runner and public provenance tests and whitespace/
  relative-link checks. No full local gate; no runtime behavior change.

References:
* [src/agents/evals/staff-grounding-guide.md](../../../src/agents/evals/staff-grounding-guide.md)
* [.copilot-tracking/research/2026-12-01/grounding-quality-eval-research.md](../../research/2026-12-01/grounding-quality-eval-research.md)

Dependencies:
* P05-T01.

## User Decisions and Requirements

* Owner requests another evaluation and improvement analysis.
* Owner selected "Evaluate real staff-model outputs; authorize up to six
  serving-model calls".
* Use one of the three additional judge runs. No new evaluator version or
  automatic retry. Keep real resident data and operational approvals excluded.
* Owner stopped the local full gate and directs CI/CD for the grounding work.

No material planning decision remains; participation is agent-owned.

## Planning Readiness and Next Step

Planning was ready; P05 and P06 have now completed. The automatic parent
continues follow-up assessment. Critique and Review were skipped by the
child-loop default, not reported as passed.

## Scope and Non-Goals

Synthetic, case-free Employee QA only. No worker acceptance, production calls
through shared application state, deployment, prompt change or legal decision.

## Functional Requirements

* FR-101: Six or fewer genuine serving-model calls, with exact inputs and
  independently captured outputs; expected answers never enter model prompts.
* FR-102: One pinned-v2 native evaluation with durable receipts and no retries.
* FR-103: Accurate calibration-versus-quality interpretation and evidence-led
  improvement priorities, including all limitations.

## Non-Functional Requirements

* NFR-101: No private case material, secrets, overwritten evidence or hidden
  paid retries. Register durable generated assets and run focused validators.

## Risks and Open Questions

| Affected task | Risk | Handling |
| --- | --- | --- |
| P05-T01 | Service API unavailable | Record failure and IDs; no blind retry |
| P06-T01 | Easy-only pilot overclaim | Report six-case scope explicitly |
| P06-T01 | Judge/application contract mismatch | Preserve outcome and diagnose separately |

## Dependencies and Sources

The existing confirmed corpus, native runner, public LawStore and current
Azure CLI identity are reused. Business source: owner evaluation request;
no BRD, PRD or ADR requirement changes.

## Critique Disposition

Skipped by the automatic child-loop default. No critique verdict is claimed.

## Artifact Self-Check

No source or test removal. No new regression tests are planned because runtime
behavior is unchanged. Existing runner/registry/privacy tests own validation;
semantic outcome evidence comes from the actual native evaluation.
Canonical questions and CSV stay unchanged. Maximum additions: one reusable
combined pilot capture/result asset plus its registry entries and explanations.

## Follow-Up Items

Broader hard/negative/safety coverage and purpose-matched worker evaluation
remain outside the six-call allowance. Reference reader remains queued under
the parent task; this plan does not implement it.

## Handoff

Full plan is complete for the requested pilot and analysis, not quality
acceptance. New evidence is validated but not independently reviewed.
Parent publication requirements and proposed corrections remain separate.
