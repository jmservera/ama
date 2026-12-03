---
title: Critique, issue 2771 live verification
ms.date: 2026-12-03
---

Executed once. Verdict: proceed with direct amendments.

* Risk: claiming a model-written draft. Disposition: record the draft `source` and span `zf.model.kind`; state model path unproven if template. (Applied.)
* Risk: the popup redirects to sign-in, hiding the compose URL. Disposition: capture `window.open` arguments by init script. (Applied.)
* Risk: printing credentials or resident data. Disposition: runtime-only reads, assert absence in saved JSON, synthetic case only. (Applied.)
* Risk: eval resubmission cost. Disposition: one run of 6 items, no retry; first attempt failed at token acquisition before contact. (Applied.)
* Risk: leaving a throwaway evaluator version. Disposition: delete version 9 after saving results. (Applied.)
