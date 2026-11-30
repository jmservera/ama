---
title: Critique of the #2623 plan (single pass)
ms.date: 2026-11-30
---

Verdict: proceed. Execution: executed once; no repeat.

| Finding | Disposition |
| --- | --- |
| Adding a 57th slide needs builder, baseline-part and count changes across 56-slide assertions | Rejected for scope; B27 is already the on-route Tokenomics slide, so edit its card text and spoken step |
| Route adds about 10 s to B27 and would break 13:00 | Applied directly: take 5 s from S18 and 5 s from B28; total stays 670 s plus 110 s demo |
| Existing B27 wording "known gap checks use no model tokens" contradicts a model-based gap check | Applied: rules first (no tokens), decision model only for document questions rules cannot read |
| Tokens from 36 and 44 are single-call probes; comparing with the 2,522-token chat batch would imply a saving | Applied: quote only the 44-token measured call; no ratio, Cost Unknown |
| PPTX must not be hand edited; may not rebuild on Linux | Try `Invoke-Capstone.ps1 Build` to a temporary directory; regenerate pitch files from output; if the delivery PPTX cannot be rebuilt, record it as unproven |
| Bringing `src/` files raises tier to FULL | Applied: only the PR research note is brought; `src/` untouched |
