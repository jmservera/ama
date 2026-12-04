---
title: Issue 2618 phase details
ms.date: 2026-11-30
---

## Phase 1

* `gap_check.py`: `ITEMS` (one noul question per `Store.EVIDENCE` kind), `build_request`,
  `parse_answers`, thresholds (present at p >= 0.8, likely missing at p <= 0.2, otherwise uncertain;
  constructed proposals, not approved), `RELEASE` constructed-fixture record validated through
  `rai_release.missing_contract`, bounded by max_calls, max_tokens and an expiry date, and a
  call counter that refuses when the bound is spent.
* `Ai.decision(state, questions)`: POST `<decision endpoint>/providers/microsoft/v1/systemone`,
  audience `https://ai.azure.com`, bounded body and response, timeout, no retry, raises on any
  failure. Honours `data_protection.dispatch_hold("prompt_output")`. Does not use the chat meter,
  ZF_ASSIST limits or telemetry.
* Registry: `gap_check` entry (kind `retrieval-check`), contract (field `document_text`, 6000),
  monitoring spec. Dispatch needs registration and an unexpired, unspent bounded release record.

## Phase 2

* `Store.gap_check(user, case_id)`: role check, case access, clean and consent holds, reads
  eligible text documents, one Decision request per document, merges per item (max p, best source),
  audits start and end, never writes to the case. Abstains on any failure, 429, hold or low confidence.
* Server: POST `/api/cases/{id}/gap-check`.
* Chat: intent for questions about missing or incomplete documents; answer source
  `decision-gap-check`, `model_calls` = requests made, cites document links, manual fallback text.

## Phase 3

Document panel: "Check for gaps" button, result list with item, probability, status text and a
link to the source document, plus model calls and source line and manual fallback note.
`chat.js` gains the source label.

## Phase 4

Core tests (fake transport) for request shape, parsing, thresholds, abstain paths, no record change,
release bound, registry completeness; API test for the action and role refusal; run mypy, ruff,
`test_accessibility_baseline.py`, `test_content_standard.py`.
