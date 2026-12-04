# Issue 2715 critique (executed once, 2026-12-02)

Verdict: Proceed with changes. All findings dispositioned directly; no user decision needed.

| ID | Finding | Disposition |
| --- | --- | --- |
| C1 | Adding the provider to every invoke_workflow span would also tag spans with no capability, which the collector does not rewrite to invoke_agent. | Applied: set the attribute only where `gen_ai.agent.name` is set. |
| C2 | The value must be a closed vocabulary, not text from a caller. | Applied: reuse the existing `provider` literal check (`azure.ai.openai`, `microsoft.decision`); default `azure.ai.openai`. |
| C3 | The attribute also reaches the duration histogram labels; existing test caps metric labels at 3. | Applied: test asserts the cap still holds and the label set stays content-free. |
| C4 | Moving held-before-model chat spans out of error status would hide policy evidence and overlaps issues 2708 and 2713. | Rejected for this task; routed to follow-ups. |
| C5 | Live proof needs a deployed image; deployment is a production change not in scope. | Accepted: live effect stays unproven; offline test proves emission. |
