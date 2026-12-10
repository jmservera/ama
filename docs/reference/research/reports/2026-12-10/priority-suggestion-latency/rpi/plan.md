# Priority suggestion latency

## Executive Summary

Reduce repeated privacy screening without changing the model input, validation or saved recommendations. Use a fresh portfolio snapshot for the returned view. Deploy using the owner-approved demo-only exception; do not push to Git.

## What You May Not Know

The measured end-to-end wait is mostly outside the model. Only live measurement can establish the improvement the user will see.

## Phase Checklist

P01 changes the priority preparation and view rendering in `Store`; no new connections are introduced.

<!-- rpi:phase id=P01 -->
### [x] P01: Remove duplicate scans

Goals: Reuse the same portfolio screening data in each coherent phase.

<!-- rpi:task id=P01-T01 -->
#### [x] P01-T01: Optimize and test priority screening

  Goals: One scan for preparation, one fresh scan when rendering, with the same case-specific results.

  Requirements: FR-001, NFR-001.

  Details: Pass the existing out-of-scope snapshot explicitly to each caller of the screening helper. Add fixed-name trace stages before and after the model, as requested in the follow-up. Add at most two tests to the existing priority test file, covering scan reuse, freshness across phases, and span timing and metadata boundaries. No removals, generated targets or public API changes.

  References: [Research](../../research/2026-12-10/priority-suggestion-latency-research.md); [Store](../../../src/core/src/zava_forward/core/store.py); [projection](../../../src/core/src/zava_forward/core/projection.py).

  Dependencies: none.

Dependencies: clean topic branch based on current origin/main.

Changes in the map: priority preparation and view rendering.

<!-- rpi:phase id=P02 -->
### [x] P02: Validate release and measure

Goals: Verify the candidate and measure the live result without publishing to Git.

<!-- rpi:task id=P02-T01 -->
#### [x] P02-T01: Validate and deploy the demo API only

  Goals: A healthy immutable demo revision and a comparable priority timing sample, or a recorded blocker.

  Requirements: NFR-001, NFR-002.

  Details: Run focused core tests, lint and type checking, retain independent scoped review and commit the reviewed candidate locally. Owner approved the named synthetic-demo exception: full local gate not run. Verify activity and current ready revision before rollout. Publish through the approved single-IP default-deny registry window, restoring public access, export policy and IP rules. Change only the API image and revision suffix. Record health, rollback and live timing evidence. No model, database or app configuration changes.

  References: [Local gate](../../../src/README.md#local-rpi-gate).

  Dependencies: P01-T01; targeted checks, independent scoped assessment and explicit demo-only approval before rollout.

Dependencies: P01.

Changes in the map: deployed demo API revision only.

## User Decisions and Requirements

* FR-001: Preserve screening, citations, candidate selection, model routing, audit and review behaviour.
* NFR-001: Verify two independent phases of screening and quantify latency without recording resident data.
* NFR-002: No Git push before the owner's manual check. Deploy only the demo API under the explicitly approved demo-only exception. Ordinary publication and release requirements remain.

## Planning Decisions and Feedback

Agent-owned. Reuse the existing explicit snapshot parameter, rather than broad caching, so the two phases cannot share stale data. No change to fallback scoring.

## Readiness and Risks

P01 and P02 complete under the explicit demo-only exception. The image is Healthy/Running with its template invariant unchanged. Authenticated AI samples took 42.002 s and 29.452 s versus the 78.62 to 88.04 s baseline. An intervening 35.025 s sample safely fell back on `withheld_value` validation. The last pending AI result displayed five cited cases in the same order as the response. Registry restoration passed; no Git push occurred. Owner manual review remains before publication.

## Critique Disposition

Standard; execution complete, original verdict Revise. PC-001 first resolved by correcting the evidence/commit/gate order. The subsequent explicit demo-only exception waives the full local gate for this deployment only; targeted checks and independent review remain. The original adverse critique is preserved.

## Follow-Up Items

If material latency remains after rollout, break out SQL lock and publication times.
