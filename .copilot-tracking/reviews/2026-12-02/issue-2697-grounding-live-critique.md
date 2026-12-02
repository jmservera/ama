---
title: Critique, issue 2697 grounding plan
date: 2026-12-02
---

Executed once. Verdict: proceed. Findings applied directly.

* F1 The reference lookup must not run on withheld, refused, consent or gap-check replies. Applied: the step runs only when the final kind is `answer` from `workflow-only`.
* F2 Case citations must remain first and unchanged. Applied: reference keys are appended.
* F3 A held financial attribution clears citations in `finalize`; receipt fields must reflect final citations. Applied: receipt fields are computed from the final `cites` after the save.
* F4 Hashes must be the source document hash, not the snapshot hash. Applied: use `content_hash` of each bundle source.
* F5 Live proof is not possible without a deploy of unpushed code. Recorded as unproven for the demo.
