---
title: Issue 2828 live check, revision 337 (2026-12-04)
description: Why Awaab's Law answers omitted 24 hours on revision 337, the fix, gap-check calibration findings and a per-criterion table
ms.date: 2026-12-04
---

Refs #2828. Synthetic demo, desktop only, owner decisions of 2026-11-18. Live read: `ca-cutover-test-demo-api` revision 337 (commit c0f2f65f3), evidence file `/tmp/baseline-live-337-evidence.txt` (not committed; it holds conversation ids CT-0667eb97ee614573, CT-749acc84aef84d94, CT-0b478c0f09db4653, CT-ea0dba1d94434c96, CT-87915b0f88b44b0a, CT-9d79f86b0b414f0d).

## Why 24 hours was missing

* Three further live asks (case page twice, home page once, 2026-12-04) returned `answer` from `generative_model`, citing guidance #0006 and regulations #0018, stating 10 and 5 working days and never 24 hours.
* The local bundle for the same question shows guidance #0006 states 24 hours, 10, 5 and 3 working days. The model cited the source that held the sentence and left it out.
* The replacement added by #2835 ran only when a draft was withheld, abstained or failed the source check. The source check tests claims that are present; an omission passes it. The prompt also did not name the timescales.
* The stored-provision answer (`law_answer`) took sentences in source order up to six lines and four per source, so 24 hours could fall outside the budget. Home page run 1 (origin decision_rule) is a draft that failed the source check and took that answer.

## Fix (local, not deployed)

* `chat_panel`: the law prompt now names the required timescales that the supplied excerpts state; a draft that passes the check but omits one of them is replaced by the stored-provision answer. The source check is unchanged.
* `law_answer`: required timescales (24 hours, 10 working days, 5 working days) are covered before the remaining lines fill the budget.
* Tests in `src/core/tests/test_awaabs_law_answer_2828.py`: omitting draft replaced on the case and home page, prompt hint, coverage-first fallback.
* Trade-off: a replaced draft is origin decision_rule, so the baseline check wanting a generative answer passes only when the model states all three timescales, which the new prompt asks for.

## Gap check calibration (ZF-2025-0031)

* Three live runs: two returned EPC 0.7 uncertain, Survey 0.925, Design 0.51 uncertain, Consent 0.003; the third abstained (model did not answer). Identical numbers point to wording, not noise.
* The model sees only epc-certificate.txt and condition-survey.txt. All other files, including epic113-probe-pending.txt, are held by data protection and never sent.
* Likely cause: since #2834 bundles the documents into one request, the item questions still said "this document". They now ask about "any of the documents", and the Design question states that general energy saving recommendations are not a design. Thresholds (0.8 and 0.2) and the unsupported_claims rules are unchanged; a unit test pins the thresholds and the wording.
* Effect on the live model is not proven; it needs a deployment.

## Stray demo file

`epic113-probe-pending.txt` (kind Other) and `epc-43-twyford-close.txt` remain on ZF-2025-0031. Nothing was deleted. For owner approval: run `demo_document_seed repair-baseline` (it retires `BASELINE_STRAY_FILES`) against the demo data.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Exact question asked 3 times from the case page | Unproven live | Revision 337 fails 3 of 3; fix proven locally only, not deployed |
| Exact question asked 3 times from the home page | Unproven live | Revision 337 fails 3 of 3 (run 1 decision_rule); fix proven locally only |
| 1 model call per answer | Proven (current) | Live consumption showed 1 call; replacement adds no call |
| Source check pass | Proven (current) | Live drafts passed; check unchanged |
| 10 working days, 5 working days and 24 hours stated | Proven locally, unproven live | Tests assert all three on omitting draft, held meter and rejected draft |
| Each cited | Proven (current) | Live citations name Awaab's Law provisions; replacement cites the quoted sources |
| Conversation id on each answer | Proven | All six live runs carry CT- ids |
| Chat latency | Unproven | 10 to 18 s live; the issue states no target |
| Meter-held fallback states the timescales | Proven locally | `test_held_meter_answers_from_provisions_not_case_card_text` |
| Duplicate 'Resident decision' line | Not examined | Outside this live check |
| Gap check EPC likely present, Design likely missing | Unproven | Wording changed locally; live model effect needs a deployment |
| Stray file reverted | Not done by design | Owner approval and `demo_document_seed` required |

## Local validation

* `unittest` for `test_awaabs_law_answer_2828`, `test_chat_panel`, `test_reference_grounding` (137 tests), api `test_gap_check`, `test_doc_analysis`, agents `test_epic104_bounded_ai_invariants`: pass. `ruff` clean. `mypy` shows only three errors that exist without this change (missing OpenTelemetry stubs, one unused ignore).
* `test_telemetry` shows two errors from the missing OpenTelemetry exporter, also without this change.
* Not run: `rpi-checks.py --all` (coordinator runs gates); no deployment.
