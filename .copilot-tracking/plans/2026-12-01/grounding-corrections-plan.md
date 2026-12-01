---
description: Two bounded corrections selected in canvas FU-1
ms.date: 2026-12-01
---

# RPI Plan: Grounding corrections

## Task Metadata

* Task: `grounding-corrections`, child of `agent-reference-grounding`.
* Evidence: [original review](../../reviews/logs/2026-12-01/agent-reference-grounding-review.md),
  RV-001 and RV-002; original research is reused.

## Executive Summary

Preserve case-backed chat when optional references exceed the actual input
budget. Secure evaluation evidence before hosted side effects and expose
recovery identifiers if final persistence fails. No new hosted inference,
activation, deployment or push is included.

### What You May Not Know

A reference bundle can expand when encoded inside the prompt. The hard limit
must apply to the final prompt. An incomplete receipt is not a successful run.

## Phase Checklist

P03 changes two existing parts, chat prompt assembly and the evaluation runner;
their connections remain unchanged.

<!-- rpi:phase id=P03 -->
### [x] P03: Correct reference budgeting and receipt reservation

Goals:
* Restore the bounded case-backed path and retain paid-run recovery evidence.

Dependencies:
* Verified RV-001/RV-002 evidence and owner selection FB-001.

Changes in the map: chat prompt assembly and evaluation runner.

<!-- rpi:task id=P03-T01 -->
#### [x] P03-T01: Fit optional references to the remaining actual prompt budget

Goals:
* A previously in-budget case question still gets its case-backed path.

Requirements:
* FR-006, NFR-004.

Details:
* Measure the serialized prompt plus system instructions. If references do not
  fit, omit the entire optional bundle, not case facts or history, and disclose
  the omission in any answer. Keep the existing limit for over-budget case-only
  prompts and retain normal reference drift checks when references are used.
* Add at most one focused core test method covering the exact cap and one
  character below the base requirement. No test removals.
* Run grounding and core chat/routing/contracts tests, component Ruff and mypy.

References:
* [src/core/src/zava_forward/core/chat_panel.py](../../../src/core/src/zava_forward/core/chat_panel.py).
* [src/core/tests/test_reference_grounding.py](../../../src/core/tests/test_reference_grounding.py).

Dependencies:
* None.

<!-- rpi:task id=P03-T02 -->
#### [x] P03-T02: Reserve and flush evidence before hosted side effects

Goals:
* Output-path failure causes zero service calls; post-submit failure remains
  recoverable without spending again.

Requirements:
* FR-007, NFR-004.

Details:
* Exclusively create and flush an explicitly incomplete receipt before hosted
  work. Preserve previous receipts. Emit each service-created identifier
  immediately; persistence errors remain explicit and are never retried.
* Add at most two mocked agents test methods for reservation races and final
  write failure. No paid calls, test removals, new dependencies or SDK changes.
* Run agents runner tests, Ruff and bare mypy. Update the evaluation guide and
  core component contract with the corrected behaviour.

References:
* [src/agents/evals/run_staff_grounding.py](../../../src/agents/evals/run_staff_grounding.py).
* [src/agents/tests/test_staff_grounding_evals.py](../../../src/agents/tests/test_staff_grounding_evals.py).

Dependencies:
* None.

## User Decisions and Requirements

* FB-001 selects FU-1; FB-002 selects FU-2 afterwards.
* Automatic progression and agent-owned decisions are inherited.
* Drop optional references as a whole rather than silently truncating metadata
  or reducing existing case/history context.

## Planning Readiness and Next Step

Ready. Both corrections are supported by verified source-ordering evidence.
No new research or material product decision is needed.

## Functional Requirements

* FR-006: preserve the case-backed path and disclose optional reference omission.
* FR-007: reserve evidence before side effects and expose recovery identifiers.

## Non-Functional Requirements

* NFR-004: preserve hard caps, permissions, source checks, finite paid authority,
  explicit errors and earlier evidence; use only local synthetic validation.

## Critique Disposition

Skipped by the RPI parent under the child-loop default. Original critique and
Review remain retained; this does not establish publication acceptance.

## Follow-Up Items

FU-2 owns missing independent coverage and full publication gates after P03.

## Handoff

Changes: `.copilot-tracking/changes/2026-12-01/grounding-corrections-changes.md`.
