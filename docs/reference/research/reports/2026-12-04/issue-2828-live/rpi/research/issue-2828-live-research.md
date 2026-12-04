# Research: issue 2828 live check, revision 337 (2026-12-04)

Research disposition: executed. Planning Readiness: Ready.

## Evidence

* /tmp/baseline-live-337-evidence.txt: 5 of 6 Awaab's Law runs miss 24 hours; home run 1 origin decision_rule.
* Live probe (3 asks, read-only apart from the chat thread, credentials read at runtime and never printed): all three answers kind answer, origin generative_model, cited guidance #0006 and regulations #0018, stated 10 and 5 working days, never 24 hours.
* Local bundle for the same question (docs/reference/regulatory seed): guidance #0006 states 24 hours, 10, 5 and 3 working days. The model cited the very source that holds the 24 hours sentence and left it out.

## Root cause (law answer)

1. The prior fix (#2835) only replaced a draft that was withheld, abstained or failed the source check. A draft that passes the check but omits a stated timescale was accepted, so the check cannot catch an omission (it tests claims that are present, not claims that are missing).
2. The prompt told the model to state every timescale but did not name them.
3. The rules fallback `law_rules_answer` fills six lines in source order. When early sources hold several 10/5/3 working-day sentences, 24 hours can fall past the budget. Home run 1 (decision_rule) was a draft that failed the source check and took this fallback; the baseline requires a generative answer there, so only the prompt change can move it, the fallback keeps it honest.

## Gap check (ZF-2025-0031)

* Live: 3 identical asks; two returned EPC 0.7 uncertain, Survey 0.925, Design 0.51 uncertain, Consent 0.003; the third abstained (model did not answer). Identical probabilities across runs show a deterministic wording effect, not noise.
* The model sees only epc-certificate.txt and condition-survey.txt; every other file (including epic113-probe-pending.txt) is held by data protection and never sent.
* Likely cause: after #2834 bundled documents into one call, the four item questions still say "this document". With two documents in the request a model hedges on "this document is an EPC" (one of two is) and on "this document contains a design" (neither does, but the EPC text mentions recommendations).
* Thresholds (PRESENT_AT 0.8, MISSING_AT 0.2) and the unsupported_claims source check stay unchanged. Fix is wording only: ask about "any of the documents" and tell the model that recommendations in an EPC are not a design. Live effect is unproven until a deployment, which this task is not authorised to do.

## Stray file

epic113-probe-pending.txt (kind Other) is on ZF-2025-0031. Not deleted. Owner-approved revert goes through the `demo_document_seed` tool (`repair-baseline` retires files in BASELINE_STRAY_FILES). Listed for the owner.

## Follow-ups

1. Deploy the fix and rerun `check_demo_baseline.py --with-model-call` (owner-approved).
2. Owner-approved repair-baseline for the stray files.
