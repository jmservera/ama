---
title: Page-level embeddings retrieval for staff chat grounding (issue 2829, 2026-12-05)
description: Per-criterion proof for minimal page-level embeddings retrieval, with local and live evidence and the live limits
ms.date: 2026-12-05
---

Refs #2829. Synthetic demo, desktop only, owner decisions of 2026-11-18. The goal comes from the coordinator brief (owner approved, KISS and YAGNI). The GitHub issue body for #2829 describes a different piece of work (the demo AI meter and owner change requests), so its own acceptance sentence is not addressed here and is listed as unproven below.

## What was built

* One row per extracted document page: the `### Page N` provisions already held in `reg_provision`, embedded by the deployed `text-embedding-3-small` and stored in `reg_page_embedding` (base64 float32 vector, text hash, model). No sections or paragraph splitting; sources with no page headings stay on keyword retrieval.
* `ReferenceGrounding` embeds the question (skipped when the chat-case prohibited-content check matches), takes the cosine top 4 pages within the capability allowlist, and feeds them to the existing excerpt loop. Keyword search still runs for gaps and for unpaged sources. Any failure, missing table or deployment returns no hits and the current retrieval is used. The Awaab's Law requirement path is unchanged.
* Citations keep the page: the item carries `page` and a `provision` heading path ending `Page N`, the citation metadata carries `page`, the chat shows `Page: N`, and the reader opens the cited provision, which is that page.
* `infra/sql/page-embeddings.sql` (idempotent DDL) and `tools/index-page-embeddings.py` (idempotent indexer; creates the table).

## Local commands and results

| Command | Result |
| --- | --- |
| `src/core`: `PYTHONPATH=src:tests:../agents/src:../agents/tests python3 -m unittest tests.test_page_embeddings tests.test_reference_grounding` | 52 tests OK (8 new, fake embedder) |
| `src/api`: `... python3 -m unittest tests.test_lawstore tests.test_content_standard tests.test_accessibility_baseline tests.test_grounding_reader tests.test_regulatory_chat_api -q` | 116 tests OK, 14 skipped |
| `src/core` `python3 -m mypy`; `src/api` `PYTHONPATH=../core/src:../agents/src python3 -m mypy` | core 3 errors, identical to `HEAD`; api no issues |
| `infra`: `python3 -m unittest tests.test_from_empty_reproducibility_136` | 11 tests OK |

## Live evidence (resource group `ama`, no secrets printed)

* `az cognitiveservices account deployment list -g ama -n aif-cutover-test-rzsrg`: `text-embedding-3-small`, GlobalStandard, capacity 1500, Succeeded.
* A bearer-token POST to `/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-10-21` returned model `text-embedding-3-small`, 1536 dimensions, 4 prompt tokens.
* `tools/index-page-embeddings.py --sqlite` against a local law store seeded from `docs/reference/regulatory` called that live deployment: `{"pages": 795, "embedded": 795}` in 73 seconds.
* [retrieval-comparison.txt](./2026-12-05-issue-2829-page-embeddings/retrieval-comparison.txt) compares keyword and page retrieval for six questions on that store. Page retrieval returns the annex page (`Page 3`, `Page 1`) for the funding question and the Awaab's Law regulation pages (`Page 15`, `Page 16`, `Page 5`) for damp and mould and emergency hazards, where keyword search returned the Act-wide GDPR text. It keeps unpaged sources (MEES government response, PAS 2035 overview) behind the two best pages. The TrustMark gap message is preserved. Page items fill the 6000-character context budget, so usually three items reach the prompt, not four.
* Live indexing of the Azure SQL law store was attempted with `tools/index-page-embeddings.py` and failed at connection: the server has Deny Public Network Access set to Yes. Changing that is an estate change outside the goal, and the running image (`ca-cutover-test-demo-api`) predates this branch, so no live retrieval was run.

## Per-criterion table

| Criterion (from the goal) | Status | Evidence |
| --- | --- | --- |
| Uses the deployed text-embedding-3-small deployment | Proven live | Deployment list, live embeddings call, 795-page index run |
| One row per document page from extracted text, SQL table, idempotent DDL under `infra/sql`, indexer in `tools/` | Proven locally | `test_index_is_idempotent_and_one_row_per_page`, `test_changed_page_text_is_reembedded`, `test_sql_file_mirrors_the_indexer_ddl`; the DDL has not been applied to Azure SQL |
| Cosine top 4 pages into the existing excerpt path | Proven locally | `test_top_four_pages_with_page_numbers_and_late_match_excerpt`; comparison file |
| Fallback to current retrieval when index or deployment is unavailable | Proven locally | `test_falls_back_to_current_retrieval` (no table, failing embedder, empty table), prohibited-content test |
| Page number kept in the citation | Proven locally | `provision` ends `Page N`, item and citation `page`, `Page: N` in chat.js; the browser rendering was not run |
| Unit tests with a fake embedder | Proven | 8 tests |
| Fix empty retrieval for held docs (WHSHF annex, Awaab's Law, MEES, PAS 2035, TrustMark, funding) | Partly proven | Local real-embedding comparison above. TrustMark has no held source, so only the gap message can appear. The empty result was not reproduced against the live app (sign-in and private SQL), and live retrieval was not run |
| Live app serves page retrieval | Unproven | Image not rebuilt or deployed; SQL not publicly reachable; indexer not run in Azure |
| Issue body: cause of AI meter fill, background traffic cap, headroom check, unapplied change requests | Unproven | Different scope from the goal; not worked here. Embedding calls are not routed through the AI meter, a gap to settle before live use |
