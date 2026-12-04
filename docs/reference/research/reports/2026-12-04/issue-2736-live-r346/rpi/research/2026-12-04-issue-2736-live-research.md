# Research: issue 2736 live (opened 2026-12-04)

Disposition: executed. Issue body has no checkboxes; criteria come from the title and prior notes (2026-12-02 table, 2026-12-04 r345 note on branch test/code-live-20261204T213502Z, commit e4a24cdc0f).
Open item from prior note: model-written safety answer passing gates live (unproven; demo AI limit). Live revision now 0000346, image r6-a4b3d4c02.
Planning Readiness: Ready.

## Findings (live, revision 0000346, image r6-a4b3d4c02, test user, desktop)
* Model path exercised: general agent returned `generative-grounded` / `generative_model` answers with case-record citations on ZF-2025-0122 (safety questions, with a hold) and 0150, 0151; funding question on 0148. The r345 gap (model path unproven) is closed.
* Defect still live: "What safety questions should I ask on this case?" abstains ("I cannot answer that from the sources you are permitted to see") on ZF-2025-0148, ZF-2025-0331, ZF-2026-0741 (repeatable on 0148 twice). Cause: INTENTS "safety" regex in chat_case_answers.py lacks "questions", so the phrase misses the rules-first path and the model answer fails the citation gate. The earlier fix (commit 4879d13237 on test/code-live-20261204T203449Z) was never merged, so main and the live image lack it.
* Rules-first phrasings ("non-compliant safety rules") answer on every sampled case.
