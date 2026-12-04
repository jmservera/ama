# Critique: issue 2828 plan (one pass, 4 Dec 2026)

Execution: single final-candidate critique by the worker, adversarial stance. Verdict: proceed with amendments applied directly.

1. Risk: ranking by timescale markers could pin irrelevant timescale passages (for example a data-protection 30 days passage) for other questions. Disposition: applied; marker pinning runs only for law-intent questions and only among Awaab sources already allowed by the capability.
2. Risk: a rules answer that quotes sentences could leak the "5 working days" claim from guidance without caveat. Disposition: applied; the visible reference notice and the "rules only, no model wrote it" note are appended, and a person remains the decision owner.
3. Risk: the new source key must pass every consumer (telemetry, labels, UI). Disposition: applied in Phase 2 list, tests assert the mapping.
4. Risk: the model-call check posts to the live app and creates chat threads; the existing check is GET-only by design. Disposition: applied; the POST client is separate, opt-in, and the read-only wrapper is untouched.
5. Conflict with confirmed decisions: none. Raising limits, redeploying or role changes are excluded.
6. Gap: the model may still ignore the instruction and refuse. Disposition: accepted, recorded as live-unproven until a redeploy; the fallback now answers correctly in that case only when the draft is rejected, not when the model gives a shallow but supported answer. A shallow supported "sources do not specify" answer is detected by the check, not by runtime code, so the demo preflight fails visibly.
