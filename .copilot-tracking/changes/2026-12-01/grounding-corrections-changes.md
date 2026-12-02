---
description: FU-1 bounded corrections and local evidence
ms.date: 2026-12-01
---

# RPI Changes: Grounding corrections

## Scope and Status

P03-T01/T02 complete and locally validated. Original Review remains
Partial/Defects found; its findings and outcome are preserved. No paid call ran.

## Completed Work

### P03-T01: Optional references respect the actual remaining input budget

Chat builds and measures the final serialized input. If references do not fit,
it restores the exact original case/history prompt and system instructions,
omits reference citations and discloses the omission in the answer. It retains
the original no-call fallback when the case-only prompt exceeds its hard cap.
Normal reference inclusion and source-drift withholding are unchanged.
The regression checks equality to the original prompt at its exact required
length, then verifies zero calls one character below that length.

### P03-T02: Hosted evidence is reserved before side effects

Hosted commands exclusively create and flush/fsync an incomplete receipt before
opening the project client. They print created evaluation and run IDs immediately
without response content. Final persistence failures propagate explicitly and
never cause a retry. The core component guide and evaluation guide now explain
the corrected behaviour and recovery boundary.

## Validation

* Grounding composition: 12 tests passed, including the exact-limit regression.
* Core chat/routing/task contracts: 98 tests passed.
* Native runner: eight tests passed, including a raced/unwritable destination
  with zero service calls and final-write failure with captured recovery IDs.
* API chat/gap-check: 94 tests passed, one opt-in browser skip. The first run
  exposed an existing system-budget test that counted optional references as
  mandatory input. It now isolates reference sources so it continues testing
  the selected case-system limit; the new core test covers reference omission.
* Ruff lint/format: corrected files pass; the first lint caught one overlong
  qualification string, corrected before final checks.
* Bare agents mypy: 72 files pass. Core mypy retains the one unrelated
  pre-existing unused-ignore at device_provision.py:127 across 441 files.
* Full publication validation belongs to FU-2. No native evaluator was created
  or called by these mocked tests.

## Plan Updates and Remaining Work

The directly dependent API assertion was isolated without removing its cap,
zero-call or audit assertions. No scope or safety boundary changed.
FU-2 owns the limited independent confirmation and publication gates. The owner
subsequently authorized up to three new paid eval runs if needed and requested
the reference-reader design only after grounding is finished and pushed. This
child used no new paid run and made no remote write.

## Business Alignment

None: this child restores the accepted behaviour rather than changing a
BRD, PRD or ADR requirement.

## Blockers and Remaining Work

No local implementation blocker. FU-2 remains queued for independent coverage,
the complete external gate and explicit publication authority.
