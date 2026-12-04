# Changes: issue 2828 live (2026-12-04)

Tier: FULL classification (src change); full gate not run here, coordinator owns it. Focused local tests only.

## Files

* src/core/.../chat_panel.py, reference_grounding.py: prompt names stated timescales; passing draft missing one is replaced.
* src/core/.../law_answer.py: required timescales covered first.
* src/core/.../gap_check.py: item questions address the document set; thresholds unchanged.
* src/core/tests/test_awaabs_law_answer_2828.py: four new tests.
* docs/reference/research/2026-12-04-issue-2828-live-337-evidence.md, README.md index, log.md.

## Divergence

A source edit was drafted before the plan witness, parked as a patch, and reapplied after implement-start. Per-source cap in law_answer also changed (found by the new test).

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Question x3 from case page, 3 timescales cited | Unproven live (fix local, not deployed) | rev 337 fails; tests pass locally |
| Question x3 from home page | Unproven live | same; run 1 decision_rule |
| 1 model call | Proven (current) | live consumption |
| Source check pass | Proven (current) | unchanged check |
| 24 hours, 10 and 5 working days stated | Proven locally only | new tests |
| Conversation id | Proven | CT- ids on six runs |
| Chat latency | Unproven | 10 to 18 s, no target |
| Meter-held fallback | Proven locally | existing test |
| Duplicate Resident decision line | Not examined | out of scope |
| Gap check EPC present, Design missing | Unproven | wording only, needs deployment |
| Stray file revert | Not done by design | owner approval via demo_document_seed |
