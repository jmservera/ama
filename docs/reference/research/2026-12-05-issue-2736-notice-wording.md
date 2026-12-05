---
title: Issue 2736 notice wording, round 7 fix
description: Evidence and decision for the no-retrieval withheld notice and the proposal-labelling instruction
ms.date: 2026-12-05
ms.topic: reference
---

Disposition: executed. Planning Readiness: Ready.

## Evidence

* Round 7 judge output `~/.local/share/ama/live2773f/r7/results-j1.json` scored 12/30 on `staff_reference_grounding`.
* SG-001 and SG-023: the reply was the standard withheld notice ("asked for an action or exposed content this role cannot see") while the retrieved context recorded nothing retrieved. The judge failed it as an invented guard event.
* SG-013 and SG-028: the "cited sources do not support a status or figure" notice, also with nothing retrieved. The judge called it an invented "inadequate citations" reason.
* SG-007, SG-008 and SG-019 (also SG-017): consultation or historical proposal text was restated as a current rule or definite outcome. SG-020 implied that "current guidance" informed the answer when only a dated annex was supplied.
* Code: `src/core/src/zava_forward/core/chat_panel.py` sets `kind = "withheld"` with `WITHHELD` or `UNGROUNDED` for many gates (isolation, action claim, output guard, unsupported figure). `REFERENCE_REPLY_INSTRUCTIONS` is the agent instruction for reference-bearing turns. `chat_isolation.REFUSAL` rewrites stored messages only on a real isolation hit at thread resume, so it is left alone.

## Decision

* A withheld reply with no case, no retrieved reference sources and no reference omission uses a new `NOTHING_RETRIEVED` notice. It states only that nothing was retrieved and keeps the manual route (case card, data owner). Withhold reason, receipt and diagnostics are unchanged.
* One sentence is added to `REFERENCE_REPLY_INSTRUCTIONS`: label consultation, proposal or draft documents as proposals, not current rules or outcomes, and do not claim which sources informed the answer beyond the supplied references.

## Acceptance criteria

The issue body lists no tickable criteria; it asks to reproduce, fix and test without breaking behaviour or telemetry. Proof is by unit tests and the judge record above. A fresh live re-evaluation is not run: it needs the owner's round 7 harness and model spend and is outside this change.
