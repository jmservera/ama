---
title: Critique of the issue 2737 live verification plan
description: One final-candidate critique of the live verification approach and the decision to change no source
ms.date: 2026-12-03
---

Critique executed once, on the final candidate plan (docs and evidence only).

## Findings

* The staff grounding comparison is indicative only: live HTTP capture, one sample per item, nano model, context rebuilt from citations. Disposition: accepted; stated in the note with both capture forms (ids only and full citation text) so the capture artefact is separable from answer quality.
* A single withheld multi-agent reply on 0122 could be a defect or model variance. Disposition: sampled six fresh-thread API calls; the withhold did not recur, and the raw reply is unavailable. No source change without the cause; recorded as a follow-up. Changing src would also force the FULL tier, which the brief forbids running (`rpi-checks.py --all`).
* Isolation must not be loosened. Disposition: no gate, ledger or meter change is planned.
* The 7 failed chat spans after 09:32Z could be mine or other users'. Disposition: reported as unseparated; not attributed.
* Throwaway Foundry resources must be removed. Disposition: evaluator version 9 and both evaluations deleted and the note says so.

## Verdict

Proceed with the plan as written; no finding conflicts with a confirmed decision and none needs a user decision.
